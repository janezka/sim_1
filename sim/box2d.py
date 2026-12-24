"""Box2d: the 2D simulation sandbox holding Bodies.

Units: all quantities are in SI units.

    distance, position   m       (metre)
    time, dt             s       (second)
    mass                 kg      (kilogram)
    velocity             m/s
    momentum             kg·m/s
    energy               J       (joule = kg·m²/s²)
    acceleration         m/s²
"""

import math

from .constants import G
from .point import Point
from .trajectory import DATASET_FOLDER
from .vector import Vector


class Box2d:
    """The simulation sandbox: a collection of Bodies and the elapsed time (s).

    Gravity comes from two sources, which can be used together:

    G          mutual Newtonian attraction between every pair of bodies,
               F = G·m1·m2 / r².  Defaults to the real constant; 0 turns it off.
    field      a uniform gravitational field (m/s²) acting on every body,
               e.g. Vector(0, -STANDARD_GRAVITY) near Earth's surface.
               Defaults to no field.
    softening  a small distance (m) added to r so that two bodies passing
               very close do not get an almost infinite kick.  Default 0.

    record     if True (default), each body's position is appended to its
               trajectory when it is added and after every record_every-th
               step.
    record_every
               record after every Nth step only (default 1: every step).
               Long runs use much less memory with e.g. 1000.
    """

    def __init__(self, bodies=None, G=G, field=None, softening=0.0,
                 record=True, record_every=1):
        if (not isinstance(record_every, int) or isinstance(record_every, bool)
                or record_every < 1):
            raise ValueError(f"record_every must be a whole number >= 1, "
                             f"got {record_every!r}")
        self.bodies = []
        self.time = 0.0
        self.step_count = 0          # steps taken so far
        self.G = G
        self.field = field if field is not None else Vector(0, 0)
        self.softening = softening
        self.record = record
        self.record_every = record_every
        for body in bodies or []:
            self.add(body)

    def __repr__(self):
        return f"Box2d(time={self.time}, bodies={len(self.bodies)})"

    def __len__(self):
        return len(self.bodies)

    def __iter__(self):
        return iter(self.bodies)

    def add(self, body):
        self.bodies.append(body)
        self._record(body)
        return body

    def _record(self, body):
        """Append the body's current position and time to its trajectory."""
        if self.record:
            p = body.position
            body.trajectory.append(Point(p.x, p.y, self.time))

    def remove(self, body):
        self.bodies.remove(body)

    def save_trajectories(self, folder=DATASET_FOLDER):
        """Save every body's trajectory to folder, one file each.

        Returns the list of written file paths.
        """
        return [body.trajectory.save(folder) for body in self.bodies]

    def accelerations(self):
        """Gravitational acceleration of each body (m/s²), in body order."""
        # Works on plain floats instead of Vectors: the double loop runs
        # n²/2 times, and creating Vector objects there dominates the cost.
        bodies = self.bodies
        n = len(bodies)
        ax = [self.field.x] * n
        ay = [self.field.y] * n
        G = self.G
        if G != 0:
            eps2 = self.softening ** 2
            xs = [b.position.x for b in bodies]
            ys = [b.position.y for b in bodies]
            ms = [b.mass for b in bodies]
            sqrt = math.sqrt
            for i in range(n):
                xi, yi, mi = xs[i], ys[i], ms[i]
                axi = ayi = 0.0                        # bi's sum, kept local
                for j in range(i + 1, n):
                    dx = xs[j] - xi                    # from bi to bj
                    dy = ys[j] - yi
                    r2 = dx * dx + dy * dy + eps2
                    if r2 == 0:
                        continue                       # same spot: no direction
                    k = G / (r2 * sqrt(r2))            # G / r³
                    kj = k * ms[j]                     # bi pulled toward bj
                    axi += dx * kj
                    ayi += dy * kj
                    ki = k * mi                        # bj pulled toward bi
                    ax[j] -= dx * ki
                    ay[j] -= dy * ki
                ax[i] += axi
                ay[i] += ayi
        return [Vector(x, y) for x, y in zip(ax, ay)]

    def step(self, dt=1.0):
        """Advance the simulation by dt seconds (default 1 s).

        Uses semi-implicit Euler: first gravity updates every velocity,
        then every body moves with its new velocity.  This keeps orbits
        stable much longer than plain Euler.

        One pass over the bodies does the update and the recording.
        """
        acc = self.accelerations()
        self.time += dt
        self.step_count += 1
        t = self.time
        record = self.record and self.step_count % self.record_every == 0
        for body, a in zip(self.bodies, acc):
            v, p = body.velocity, body.position
            vx = v.x + a.x * dt
            vy = v.y + a.y * dt
            px = p.x + vx * dt
            py = p.y + vy * dt
            body.velocity = Vector(vx, vy)
            body.position = Vector(px, py)
            if record:
                body.trajectory.append(Point(px, py, t))

    def total_mass(self):
        """Sum of all masses, kg."""
        return sum(body.mass for body in self.bodies)

    def total_momentum(self):
        """Sum of all momenta, kg·m/s."""
        return sum((body.momentum() for body in self.bodies), Vector(0, 0))

    def center_of_mass(self):
        """Mass-weighted average position, m."""
        total = self.total_mass()
        if total == 0:
            raise ValueError("Box2d has no bodies")
        weighted = sum((body.position * body.mass for body in self.bodies),
                       Vector(0, 0))
        return weighted / total

    def kinetic_energy(self):
        """Sum of kinetic energies, J."""
        return sum(body.kinetic_energy() for body in self.bodies)

    def potential_energy(self):
        """Gravitational potential energy of the system, J.

        Mutual part: -G·m1·m2 / r for every pair.
        Field part:  -m·(field · position) for every body (zero at the origin).
        """
        energy = -sum(body.mass * (self.field * body.position)
                      for body in self.bodies)
        if self.G:
            eps2 = self.softening ** 2
            n = len(self.bodies)
            for i in range(n):
                for j in range(i + 1, n):
                    bi, bj = self.bodies[i], self.bodies[j]
                    d = bj.position - bi.position
                    r = math.sqrt(d * d + eps2)
                    if r:
                        energy -= self.G * bi.mass * bj.mass / r
        return energy

    def total_energy(self):
        """Kinetic + potential energy, J.  Should stay nearly constant."""
        return self.kinetic_energy() + self.potential_energy()

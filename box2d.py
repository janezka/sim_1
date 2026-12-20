"""A 2D simulation sandbox (Box2d) holding point bodies (Body).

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

from vectors import Vector

G = 6.674e-11                # gravitational constant, N·m²/kg² (m³/(kg·s²))
STANDARD_GRAVITY = 9.80665   # Earth's surface gravity, m/s²


class Body:
    """A point mass.

    position  Vector, m
    mass      number, kg
    velocity  Vector, m/s
    """

    def __init__(self, position, mass=1.0, velocity=None):
        if mass <= 0:
            raise ValueError("mass must be positive")
        self.position = position
        self.mass = mass
        self.velocity = velocity if velocity is not None else Vector(0, 0)

    def __repr__(self):
        return (f"Body(position={self.position!r}, mass={self.mass}, "
                f"velocity={self.velocity!r})")

    def momentum(self):
        """Momentum vector, kg·m/s."""
        return self.velocity * self.mass

    def kinetic_energy(self):
        """Kinetic energy, J."""
        return 0.5 * self.mass * (self.velocity * self.velocity)

    def move(self, dt):
        """Advance the position by the current velocity over dt seconds."""
        self.position = self.position + self.velocity * dt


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
    """

    def __init__(self, bodies=None, G=G, field=None, softening=0.0):
        self.bodies = list(bodies) if bodies is not None else []
        self.time = 0.0
        self.G = G
        self.field = field if field is not None else Vector(0, 0)
        self.softening = softening

    def __repr__(self):
        return f"Box2d(time={self.time}, bodies={len(self.bodies)})"

    def __len__(self):
        return len(self.bodies)

    def __iter__(self):
        return iter(self.bodies)

    def add(self, body):
        self.bodies.append(body)
        return body

    def remove(self, body):
        self.bodies.remove(body)

    def accelerations(self):
        """Gravitational acceleration of each body (m/s²), in body order."""
        acc = [self.field for _ in self.bodies]
        if self.G == 0:
            return acc
        eps2 = self.softening ** 2
        n = len(self.bodies)
        for i in range(n):
            bi = self.bodies[i]
            for j in range(i + 1, n):
                bj = self.bodies[j]
                d = bj.position - bi.position          # from bi to bj
                r2 = d * d + eps2
                if r2 == 0:
                    continue                           # same spot: no direction
                k = self.G / (r2 * math.sqrt(r2))      # G / r³
                acc[i] = acc[i] + d * (k * bj.mass)    # bi pulled toward bj
                acc[j] = acc[j] - d * (k * bi.mass)    # bj pulled toward bi
        return acc

    def step(self, dt=1.0):
        """Advance the simulation by dt seconds (default 1 s).

        Uses semi-implicit Euler: first gravity updates every velocity,
        then every body moves with its new velocity.  This keeps orbits
        stable much longer than plain Euler.
        """
        for body, a in zip(self.bodies, self.accelerations()):
            body.velocity = body.velocity + a * dt
            body.move(dt)
        self.time += dt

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


if __name__ == "__main__":
    # --- No gravity: bodies move in straight lines -------------------------
    box = Box2d(G=0)
    p = box.add(Body(Vector(0, 0), mass=2, velocity=Vector(1, 0)))
    q = box.add(Body(Vector(10, 0), mass=1, velocity=Vector(-1, 1)))

    print(box)
    for body in box:
        print(" ", body)

    for _ in range(3):
        box.step(0.5)
    print("after 3 steps of 0.5 s:", box)
    print(f"  p at ({p.position}) m,  q at ({q.position}) m")
    print(f"total momentum: ({box.total_momentum()}) kg*m/s")
    print(f"center of mass: ({box.center_of_mass()}) m")

    assert len(box) == 2
    assert box.time == 1.5
    assert p.position == Vector(1.5, 0)
    assert q.position == Vector(8.5, 1.5)
    assert box.total_momentum() == Vector(1, 1)
    assert box.center_of_mass() == Vector(11.5 / 3, 0.5)
    assert p.kinetic_energy() == 1

    box.step()                       # default dt = 1 s
    assert box.time == 2.5
    assert p.position == Vector(2.5, 0)

    # --- Uniform field: a ball dropped near Earth's surface ---------------
    earth = Box2d(G=0, field=Vector(0, -STANDARD_GRAVITY))
    ball = earth.add(Body(Vector(0, 100), mass=0.5))
    for _ in range(1000):
        earth.step(0.001)
    print(f"\nball after 1 s: v = ({ball.velocity}) m/s, "
          f"height = {ball.position.y:.3f} m")
    assert ball.velocity == Vector(0, -STANDARD_GRAVITY)
    assert abs(ball.position.y - (100 - STANDARD_GRAVITY / 2)) < 0.01

    # --- Mutual gravity: a light satellite orbiting a heavy body ----------
    M, r = 1e12, 10.0                            # kg, m  (G*M = 66.74 m³/s²)
    v = math.sqrt(G * M / r)                     # circular orbit speed, m/s
    period = 2 * math.pi * r / v                 # s
    orbit = Box2d()
    star = orbit.add(Body(Vector(0, 0), mass=M))
    sat = orbit.add(Body(Vector(r, 0), mass=1, velocity=Vector(0, v)))
    e0 = orbit.total_energy()
    p0 = orbit.total_momentum()
    steps = 10000
    for _ in range(steps):
        orbit.step(period / steps)
    dist = abs(sat.position - star.position)
    drift = abs((orbit.total_energy() - e0) / e0)
    print(f"satellite after one period ({period:.2f} s): at ({sat.position}) m, "
          f"r = {dist:.4f} m, energy drift = {drift:.1e}")
    assert abs(dist - r) < 0.01 * r              # stays on its circle
    assert abs(sat.position - Vector(r, 0)) < 0.05 * r   # back where it began
    assert drift < 1e-3                          # energy conserved
    assert abs(orbit.total_momentum() - p0) < 1e-9   # momentum conserved

    # --- Two equal masses at rest fall toward each other ------------------
    pair = Box2d()
    a = pair.add(Body(Vector(-1, 0), mass=1e9))
    b = pair.add(Body(Vector(1, 0), mass=1e9))
    pair.step()
    assert a.velocity.x > 0 and b.velocity.x < 0      # pulled together
    assert a.velocity == -b.velocity                  # equal and opposite
    print("All tests passed.")

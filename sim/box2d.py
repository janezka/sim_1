"""Box2d: the 2D simulation sandbox, with the whole state held in NumPy arrays.

Units: all quantities are in SI units.

    distance, position   m       (metre)
    time, dt             s       (second)
    mass                 kg      (kilogram)
    velocity             m/s
    momentum             kg·m/s
    energy               J       (joule = kg·m²/s²)
    acceleration         m/s²

Bodies are rows: body i has position pos[i], velocity vel[i] and mass mass[i].
"""

import numpy as np

from .constants import G
from .trajectory import DATASET_FOLDER, save_trajectory
from .vector import Vector

# Largest pair block (rows x bodies) computed at once in accelerations():
# 1 million pairs, i.e. five work arrays of 8 MB each.  Up to 1000 bodies
# fit in one block; larger boxes are done a few rows at a time.
_PAIR_BLOCK = 1_000_000


def _as_xy(values, name, n=None):
    """values as an (n, 2) float array (a copy); ValueError on a wrong shape."""
    arr = np.array(values, dtype=float)
    if arr.size == 0:
        arr = arr.reshape(0, 2)
    if arr.ndim != 2 or arr.shape[1] != 2 or (n is not None and len(arr) != n):
        want = "[x, y] pairs" if n is None else f"{n} [x, y] pairs"
        raise ValueError(f"{name} must hold {want}, got shape {arr.shape}")
    return arr


class Box2d:
    """The simulation sandbox: n bodies in arrays and the elapsed time (s).

    positions   n [x, y] pairs, m
    masses      n masses, kg, all > 0 (default 1 kg each)
    velocities  n [x, y] pairs, m/s (default all at rest)

    Gravity comes from two sources, which can be used together:

    G          mutual Newtonian attraction between every pair of bodies,
               F = G·m1·m2 / r².  Defaults to the real constant; 0 turns it off.
    field      a uniform gravitational field [x, y] (m/s²) acting on every
               body, e.g. (0, -STANDARD_GRAVITY) near Earth's surface.
               Defaults to no field.
    softening  a small distance (m) added to r so that two bodies passing
               very close do not get an almost infinite kick.  Default 0.

    record     if True (default), all positions are recorded at the start
               and after every record_every-th step.
    record_every
               record after every Nth step only (default 1: every step).
               Long runs use much less memory with e.g. 1000.
    """

    def __init__(self, positions=(), masses=None, velocities=None, G=G,
                 field=None, softening=0.0, record=True, record_every=1):
        if (not isinstance(record_every, int) or isinstance(record_every, bool)
                or record_every < 1):
            raise ValueError(f"record_every must be a whole number >= 1, "
                             f"got {record_every!r}")
        self.pos = _as_xy(positions, "positions")
        n = len(self.pos)
        if masses is None:
            self.mass = np.ones(n)
        else:
            self.mass = np.array(masses, dtype=float).reshape(-1)
            if self.mass.shape != (n,):
                raise ValueError(f"masses must hold {n} values, "
                                 f"got {self.mass.shape[0]}")
            if (self.mass <= 0).any():
                raise ValueError("every mass must be positive")
        self.vel = (np.zeros((n, 2)) if velocities is None
                    else _as_xy(velocities, "velocities", n))
        self.time = 0.0
        self.step_count = 0          # steps taken so far
        self.G = G
        self.field = (np.zeros(2) if field is None
                      else np.array(field, dtype=float).reshape(2))
        self.softening = softening
        self.record = record
        self.record_every = record_every

        # Recording buffer: _rec_pos[k] holds all positions at time _rec_t[k].
        # It grows by doubling; run() reserves the room it needs up front.
        self._bufs = None            # work arrays for accelerations()
        self._rec_len = 0
        self._rec_t = np.empty(0)
        self._rec_pos = np.empty((0, n, 2))
        if record:
            self._record()

    def __repr__(self):
        return f"Box2d(time={self.time}, bodies={len(self)})"

    def __len__(self):
        return len(self.pos)

    def describe(self):
        """One line per body: number, position, velocity and mass."""
        return "\n".join(
            f"body {i + 1}: position=({x}, {y}) m, velocity=({vx}, {vy}) m/s, "
            f"mass={m} kg"
            for i, ((x, y), (vx, vy), m) in enumerate(
                zip(self.pos.tolist(), self.vel.tolist(), self.mass.tolist())))

    # ------------------------------------------------------- recording ----

    def _reserve(self, rows):
        """Make sure the buffer has room for at least `rows` more records."""
        need = self._rec_len + rows
        if need > len(self._rec_t):
            t = np.empty(need)
            p = np.empty((need, len(self), 2))
            t[:self._rec_len] = self._rec_t[:self._rec_len]
            p[:self._rec_len] = self._rec_pos[:self._rec_len]
            self._rec_t, self._rec_pos = t, p

    def _record(self):
        if self._rec_len == len(self._rec_t):
            self._reserve(max(16, self._rec_len))           # double the room
        self._rec_t[self._rec_len] = self.time
        self._rec_pos[self._rec_len] = self.pos
        self._rec_len += 1

    @property
    def recorded_times(self):
        """Times of the recorded snapshots, s: array of shape (k,)."""
        return self._rec_t[:self._rec_len]

    @property
    def recorded_positions(self):
        """Recorded positions, m: array of shape (k, n, 2)."""
        return self._rec_pos[:self._rec_len]

    def save_trajectories(self, folder=DATASET_FOLDER):
        """Save every body's recorded positions to folder, one file each.

        Body i (from 0) is saved as trajectory id i + 1.
        Returns the list of written file paths.
        """
        times = self.recorded_times
        rec = self.recorded_positions
        return [save_trajectory(folder, i + 1, rec[:, i, 0], rec[:, i, 1], times)
                for i in range(len(self))]

    # ---------------------------------------------------------- physics ----

    def accelerations(self):
        """Gravitational acceleration of each body, m/s²: array (n, 2)."""
        n = len(self)
        acc = np.empty((n, 2))
        acc[:] = self.field
        if self.G == 0 or n < 2:
            return acc
        x, y, m = self.pos[:, 0], self.pos[:, 1], self.mass
        eps2 = self.softening ** 2
        block = max(1, _PAIR_BLOCK // n)
        # Every operation writes into preallocated buffers (out=...):
        # allocating fresh n x n arrays each step would cost about as much
        # as the arithmetic itself.
        dx_b, dy_b, r2_b, r3_b, w_b = self._pair_buffers(min(block, n), n)
        for start in range(0, n, block):
            rows = slice(start, min(start + block, n))
            k = rows.stop - start
            dx, dy, r2, r3, w = (b[:k] for b in (dx_b, dy_b, r2_b, r3_b, w_b))
            np.subtract.outer(x[rows], x, out=dx)    # x_i - x_j: from j to i
            np.subtract.outer(y[rows], y, out=dy)
            np.multiply(dx, dx, out=r2)
            np.multiply(dy, dy, out=r3)
            np.add(r2, r3, out=r2)
            if eps2:
                np.add(r2, eps2, out=r2)
            np.sqrt(r2, out=r3)
            np.multiply(r3, r2, out=r3)                      # r³
            w.fill(0.0)       # same spot (also i == j): no direction, no pull
            np.divide(m, r3, out=w, where=r3 != 0)           # m_j / r³
            # Minus sign: dx points from j to i, the pull from i to j.
            acc[rows, 0] -= self.G * np.einsum("ij,ij->i", dx, w)
            acc[rows, 1] -= self.G * np.einsum("ij,ij->i", dy, w)
        return acc

    def _pair_buffers(self, rows, n):
        """Five reusable (rows, n) work arrays for accelerations()."""
        bufs = self._bufs
        if bufs is None or bufs[0].shape != (rows, n):
            bufs = self._bufs = [np.empty((rows, n)) for _ in range(5)]
        return bufs

    def step(self, dt=1.0):
        """Advance the simulation by dt seconds (default 1 s).

        Uses semi-implicit Euler: first gravity updates every velocity,
        then every body moves with its new velocity.  This keeps orbits
        stable much longer than plain Euler.
        """
        acc = self.accelerations()
        acc *= dt
        self.vel += acc
        self.pos += self.vel * dt
        self.time += dt
        self.step_count += 1
        if self.record and self.step_count % self.record_every == 0:
            self._record()

    def run(self, steps, dt=1.0):
        """Take `steps` steps of dt seconds each."""
        if self.record:
            first = self.step_count + 1
            last = self.step_count + steps
            self._reserve(last // self.record_every
                          - (first - 1) // self.record_every)
        for _ in range(steps):
            self.step(dt)

    # ------------------------------------------------------ diagnostics ----

    def total_mass(self):
        """Sum of all masses, kg."""
        return float(self.mass.sum())

    def total_momentum(self):
        """Sum of all momenta, kg·m/s."""
        return Vector(*(self.mass[:, None] * self.vel).sum(axis=0).tolist())

    def center_of_mass(self):
        """Mass-weighted average position, m."""
        total = self.total_mass()
        if total == 0:
            raise ValueError("Box2d has no bodies")
        return Vector(*((self.mass[:, None] * self.pos).sum(axis=0)
                        / total).tolist())

    def kinetic_energy(self):
        """Sum of kinetic energies, J."""
        return float(0.5 * (self.mass * (self.vel * self.vel).sum(axis=1)).sum())

    def potential_energy(self):
        """Gravitational potential energy of the system, J.

        Mutual part: -G·m1·m2 / r for every pair.
        Field part:  -m·(field · position) for every body (zero at the origin).
        """
        energy = -float((self.mass * (self.pos @ self.field)).sum())
        if self.G:
            eps2 = self.softening ** 2
            for i in range(len(self) - 1):                  # pairs i < j
                d = self.pos[i + 1:] - self.pos[i]
                r = np.sqrt((d * d).sum(axis=1) + eps2)
                m = self.mass[i + 1:][r > 0]
                energy -= self.G * self.mass[i] * float((m / r[r > 0]).sum())
        return energy

    def total_energy(self):
        """Kinetic + potential energy, J.  Should stay nearly constant."""
        return self.kinetic_energy() + self.potential_energy()

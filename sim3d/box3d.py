"""Box3d: the 3D simulation sandbox, with the whole state held in NumPy arrays.

Units: all quantities are in SI units (m, s, kg, m/s, m/s², J).

Bodies are rows: body i has position pos[i] = (x, y, z), velocity vel[i]
and mass mass[i].
"""

import numpy as np

from sim.constants import G

from .trajectory import DATASET_FOLDER, save_trajectory
from .vector3 import Vector3

# Largest pair block (rows x bodies) computed at once in accelerations().
_PAIR_BLOCK = 1_000_000


def _as_xyz(values, name, n=None):
    """values as an (n, 3) float array (a copy); ValueError on a wrong shape."""
    arr = np.array(values, dtype=float)
    if arr.size == 0:
        arr = arr.reshape(0, 3)
    if arr.ndim != 2 or arr.shape[1] != 3 or (n is not None and len(arr) != n):
        want = "[x, y, z] triples" if n is None else f"{n} [x, y, z] triples"
        raise ValueError(f"{name} must hold {want}, got shape {arr.shape}")
    return arr


class Box3d:
    """The 3D simulation sandbox: n bodies in arrays and the elapsed time (s).

    positions   n [x, y, z] triples, m
    masses      n masses, kg, all > 0 (default 1 kg each)
    velocities  n [x, y, z] triples, m/s (default all at rest)
    G           gravitational constant (default the real one; 0 = off)
    softening   distance (m) that softens very close encounters (default 0)
    record      record all positions at the start and every record_every-th step
    """

    def __init__(self, positions=(), masses=None, velocities=None, G=G,
                 softening=0.0, record=True, record_every=1):
        if (not isinstance(record_every, int) or isinstance(record_every, bool)
                or record_every < 1):
            raise ValueError(f"record_every must be a whole number >= 1, "
                             f"got {record_every!r}")
        self.pos = _as_xyz(positions, "positions")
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
        self.vel = (np.zeros((n, 3)) if velocities is None
                    else _as_xyz(velocities, "velocities", n))
        self.time = 0.0
        self.step_count = 0
        self.G = G
        self.softening = softening
        self.record = record
        self.record_every = record_every
        self._rec_t = []              # recorded times
        self._rec_pos = []            # recorded (n, 3) position snapshots
        if record:
            self._record()

    def __repr__(self):
        return f"Box3d(time={self.time}, bodies={len(self)})"

    def __len__(self):
        return len(self.pos)

    def describe(self):
        """One line per body: number, position, velocity and mass."""
        return "\n".join(
            f"body {i + 1}: position=({x}, {y}, {z}), "
            f"velocity=({vx}, {vy}, {vz}), mass={m}"
            for i, ((x, y, z), (vx, vy, vz), m) in enumerate(
                zip(self.pos.tolist(), self.vel.tolist(), self.mass.tolist())))

    # ------------------------------------------------------- recording ----

    def _record(self):
        self._rec_t.append(self.time)
        self._rec_pos.append(self.pos.copy())

    @property
    def recorded_times(self):
        """Times of the recorded snapshots, s: array of shape (k,)."""
        return np.array(self._rec_t)

    @property
    def recorded_positions(self):
        """Recorded positions, m: array of shape (k, n, 3)."""
        if not self._rec_pos:
            return np.empty((0, len(self), 3))
        return np.stack(self._rec_pos)

    def save_trajectories(self, folder=DATASET_FOLDER):
        """Save every body's recorded positions, one file each (ids 1..n)."""
        times = self.recorded_times
        rec = self.recorded_positions
        return [save_trajectory(folder, i + 1, rec[:, i, 0], rec[:, i, 1],
                                rec[:, i, 2], times)
                for i in range(len(self))]

    # ---------------------------------------------------------- physics ----

    def accelerations(self):
        """Gravitational acceleration of each body, m/s²: array (n, 3)."""
        n = len(self)
        acc = np.zeros((n, 3))
        if self.G == 0 or n < 2:
            return acc
        eps2 = self.softening ** 2
        block = max(1, _PAIR_BLOCK // n)
        for start in range(0, n, block):
            rows = slice(start, min(start + block, n))
            d = self.pos[None, :, :] - self.pos[rows, None, :]   # from i to j
            r2 = np.einsum("ijk,ijk->ij", d, d) + eps2
            r3 = r2 * np.sqrt(r2)
            w = np.zeros_like(r3)     # same spot (also i == j): no pull
            np.divide(self.mass, r3, out=w, where=r3 != 0)       # m_j / r³
            acc[rows] = self.G * np.einsum("ijk,ij->ik", d, w)
        return acc

    def step(self, dt=1.0):
        """Advance by dt seconds with semi-implicit Euler (velocity first)."""
        self.vel += self.accelerations() * dt
        self.pos += self.vel * dt
        self.time += dt
        self.step_count += 1
        if self.record and self.step_count % self.record_every == 0:
            self._record()

    def run(self, steps, dt=1.0):
        """Take `steps` steps of dt seconds each."""
        for _ in range(steps):
            self.step(dt)

    # ------------------------------------------------------ diagnostics ----

    def total_mass(self):
        """Sum of all masses, kg."""
        return float(self.mass.sum())

    def total_momentum(self):
        """Sum of all momenta, kg·m/s."""
        return Vector3(*(self.mass[:, None] * self.vel).sum(axis=0).tolist())

    def angular_momentum(self):
        """Total angular momentum about the origin, kg·m²/s: sum of m·(r × v)."""
        return Vector3(*(self.mass[:, None] * np.cross(self.pos, self.vel))
                       .sum(axis=0).tolist())

    def center_of_mass(self):
        """Mass-weighted average position, m."""
        total = self.total_mass()
        if total == 0:
            raise ValueError("Box3d has no bodies")
        return Vector3(*((self.mass[:, None] * self.pos).sum(axis=0)
                         / total).tolist())

    def kinetic_energy(self):
        """Sum of kinetic energies, J."""
        return float(0.5 * (self.mass * (self.vel * self.vel).sum(axis=1)).sum())

    def potential_energy(self):
        """Mutual gravitational potential energy, J: -G·m1·m2 / r per pair."""
        energy = 0.0
        if self.G:
            eps2 = self.softening ** 2
            for i in range(len(self) - 1):                  # pairs i < j
                d = self.pos[i + 1:] - self.pos[i]
                r = np.sqrt((d * d).sum(axis=1) + eps2)
                nz = r > 0
                energy -= self.G * self.mass[i] * float(
                    (self.mass[i + 1:][nz] / r[nz]).sum())
        return energy

    def total_energy(self):
        """Kinetic + potential energy, J.  Should stay nearly constant."""
        return self.kinetic_energy() + self.potential_energy()

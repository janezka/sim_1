"""Body: a point mass with position, velocity and a trajectory.

Units: all quantities are in SI units.

    distance, position   m       (metre)
    time, dt             s       (second)
    mass                 kg      (kilogram)
    velocity             m/s
    momentum             kg·m/s
    energy               J       (joule = kg·m²/s²)
    acceleration         m/s²
"""

from .trajectory import Trajectory
from .vector import Vector


class Body:
    """A point mass.

    position    Vector, m
    mass        number, kg
    velocity    Vector, m/s
    trajectory  Trajectory of positions, filled in by the Box2d it is in
    """

    def __init__(self, position, mass=1.0, velocity=None):
        if mass <= 0:
            raise ValueError("mass must be positive")
        self.position = position
        self.mass = mass
        self.velocity = velocity if velocity is not None else Vector(0, 0)
        self.trajectory = Trajectory()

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

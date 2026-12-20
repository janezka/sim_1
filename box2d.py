"""A 2D simulation sandbox (Box2d) holding point bodies (Body).

Units: all quantities are in SI units.

    distance, position   m       (metre)
    time, dt             s       (second)
    mass                 kg      (kilogram)
    velocity             m/s
    momentum             kg·m/s
    energy               J       (joule = kg·m²/s²)
"""

from vectors import Vector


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
    """The simulation sandbox: a collection of Bodies and the elapsed time (s)."""

    def __init__(self, bodies=None):
        self.bodies = list(bodies) if bodies is not None else []
        self.time = 0.0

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

    def step(self, dt=1.0):
        """Advance the simulation by dt seconds (default 1 s).

        Every body moves with its velocity.
        """
        for body in self.bodies:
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


if __name__ == "__main__":
    box = Box2d()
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
    print("All tests passed.")

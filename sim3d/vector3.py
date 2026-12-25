"""A simple 3D Vector class for use in simulations."""

import math


class Vector3:
    def __init__(self, x=0.0, y=0.0, z=0.0):
        self.x = x
        self.y = y
        self.z = z

    def __repr__(self):
        return f"Vector3({self.x}, {self.y}, {self.z})"

    def __str__(self):
        def term(value, unit):
            sign = "-" if value < 0 else "+"
            return f" {sign} {abs(value)}{unit}"
        return f"{self.x}i{term(self.y, 'j')}{term(self.z, 'k')}"

    def __getitem__(self, index):
        return (self.x, self.y, self.z)[index]

    def __len__(self):
        return 3

    def __eq__(self, other):
        if not isinstance(other, Vector3):
            return NotImplemented
        return (math.isclose(self.x, other.x) and math.isclose(self.y, other.y)
                and math.isclose(self.z, other.z))

    def __add__(self, other):
        return Vector3(self.x + other.x, self.y + other.y, self.z + other.z)

    def __sub__(self, other):
        return Vector3(self.x - other.x, self.y - other.y, self.z - other.z)

    def __mul__(self, other):
        """Vector3 * Vector3 is the dot product; Vector3 * number scales."""
        if isinstance(other, Vector3):
            return self.dot(other)
        return Vector3(self.x * other, self.y * other, self.z * other)

    def __rmul__(self, scalar):
        return self * scalar

    def __truediv__(self, scalar):
        return Vector3(self.x / scalar, self.y / scalar, self.z / scalar)

    def __neg__(self):
        return Vector3(-self.x, -self.y, -self.z)

    def __abs__(self):
        return self.magnitude()

    def magnitude(self):
        return math.hypot(self.x, self.y, self.z)

    def normalize(self):
        mag = self.magnitude()
        if mag == 0:
            raise ValueError("Cannot normalize a zero vector")
        return self / mag

    def dot(self, other):
        return self.x * other.x + self.y * other.y + self.z * other.z

    def cross(self, other):
        """Cross product: perpendicular to both, length |a|·|b|·sin(angle)."""
        return Vector3(self.y * other.z - self.z * other.y,
                       self.z * other.x - self.x * other.z,
                       self.x * other.y - self.y * other.x)

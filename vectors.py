"""A simple 2D Vector class for use in simulations."""

import math


class Vector:
    def __init__(self, x=0.0, y=0.0):
        self.x = x
        self.y = y

    def __repr__(self):
        return f"Vector({self.x}, {self.y})"

    def __str__(self):
        sign = "-" if self.y < 0 else "+"
        return f"{self.x}i {sign} {abs(self.y)}j"

    def __getitem__(self, index):
        return (self.x, self.y)[index]

    def __len__(self):
        return 2

    def __eq__(self, other):
        if not isinstance(other, Vector):
            return NotImplemented
        return math.isclose(self.x, other.x) and math.isclose(self.y, other.y)

    def __add__(self, other):
        return Vector(self.x + other.x, self.y + other.y)

    def __sub__(self, other):
        return Vector(self.x - other.x, self.y - other.y)

    def __mul__(self, other):
        if isinstance(other, Vector):
            return self.dot(other)
        return Vector(self.x * other, self.y * other)

    def __rmul__(self, scalar):
        return self * scalar

    def __truediv__(self, scalar):
        return Vector(self.x / scalar, self.y / scalar)

    def __neg__(self):
        return Vector(-self.x, -self.y)

    def __abs__(self):
        return self.magnitude()

    def magnitude(self):
        return math.hypot(self.x, self.y)

    def normalize(self):
        mag = self.magnitude()
        if mag == 0:
            raise ValueError("Cannot normalize a zero vector")
        return self / mag

    def dot(self, other):
        return self.x * other.x + self.y * other.y


if __name__ == "__main__":
    a = Vector(3, 4)
    b = Vector(1, 2)

    print("a =", a)
    print("b =", b)
    print("a + b =", a + b)
    print("a - b =", a - b)
    print("a * 2 =", a * 2)
    print("2 * a =", 2 * a)
    print("a / 2 =", a / 2)
    print("-a =", -a)
    print("|a| =", abs(a))
    print("a normalized =", a.normalize())
    print("a . b =", a.dot(b))
    print("a * b =", a * b)

    assert a + b == Vector(4, 6)
    assert a - b == Vector(2, 2)
    assert a * 2 == 2 * a == Vector(6, 8)
    assert abs(a) == 5
    assert a.normalize() == Vector(0.6, 0.8)
    assert a.dot(b) == 11
    assert a * b == b * a == 11
    print("a[0] =", a[0], " a[1] =", a[1])
    x, y = a
    print("unpacked:", x, y)

    assert a[0] == 3 and a[1] == 4 and a[-1] == 4
    assert a[:] == (3, 4)
    assert list(a) == [3, 4] and len(a) == 2
    try:
        a[2]
        assert False, "expected IndexError"
    except IndexError:
        pass
    assert str(Vector(3, 4)) == "3i + 4j"
    assert str(Vector(3, -4)) == "3i - 4j"
    assert str(Vector(-3, 0)) == "-3i + 0j"
    print("All tests passed.")

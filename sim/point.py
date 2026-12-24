"""Point: a position in space at a moment in time."""


class Point:
    """A position in space (x, y in m) at a moment in time (s)."""

    __slots__ = ("x", "y", "time")    # no per-object __dict__: less memory

    def __init__(self, x, y, time):
        self.x = x
        self.y = y
        self.time = time

    def __repr__(self):
        return f"Point(x={self.x}, y={self.y}, time={self.time})"

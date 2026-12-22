"""Trajectory: a sequence of timestamped points.

Units (SI): position in m, time in s.
"""

from vectors import Vector


class Point:
    """A position in space (Vector, m) at a moment in time (s)."""

    def __init__(self, position, time):
        self.position = position
        self.time = time

    def __repr__(self):
        return f"Point(position={self.position!r}, time={self.time})"


class Trajectory:
    """An ordered collection of Points."""

    def __init__(self):
        self.points = []

    def append(self, point):
        self.points.append(point)

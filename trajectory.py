"""Trajectory: a sequence of timestamped points.

Units (SI): position in m, time in s.
"""

import itertools

from vectors import Vector


class Point:
    """A position in space (Vector, m) at a moment in time (s)."""

    def __init__(self, position, time):
        self.position = position
        self.time = time

    def __repr__(self):
        return f"Point(position={self.position!r}, time={self.time})"


class Trajectory:
    """An ordered collection of Points, identified by an id.

    If no id is given, a unique integer (1, 2, 3, ...) is assigned.
    """

    _next_id = itertools.count(1)

    def __init__(self, id=None):
        self.id = id if id is not None else next(Trajectory._next_id)
        self.points = []

    def __repr__(self):
        return f"Trajectory(id={self.id!r}, points={len(self.points)})"

    def append(self, point):
        self.points.append(point)

"""Trajectory: a sequence of timestamped points.

Units (SI): position in m, time in s.

Saved file format: one point per line, space separated, no header:

    x y _ time id 0

where "_" and "0" are written literally.
"""

import itertools
import re
from pathlib import Path

DATASET_FOLDER = "Trajectories_dataset"


class Trajectory:
    """An ordered collection of Points, identified by an id.

    If no id is given, a unique integer (1, 2, 3, ...) is assigned.
    Each whitespace character in a string id (space, tab, newline, ...) is
    replaced with an underscore, so the id stays
    a single column in the saved file.
    """

    _next_id = itertools.count(1)

    def __init__(self, id=None):
        if id is None:
            id = next(Trajectory._next_id)
        elif isinstance(id, str):
            id = re.sub(r"\s", "_", id)
        self.id = id
        self.points = []

    def __repr__(self):
        return f"Trajectory(id={self.id!r}, points={len(self.points)})"

    def append(self, point):
        self.points.append(point)

    def save(self, folder=DATASET_FOLDER):
        """Write the points to <folder>/trajectory_<id>.txt and return the path.

        The folder is created if needed; an existing file is overwritten.
        """
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / f"trajectory_{self.id}.txt"
        with open(path, "w", encoding="utf-8") as f:
            for p in self.points:
                f.write(f"{p.x} {p.y} _ {p.time} {self.id} 0\n")
        return path

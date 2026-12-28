"""Saving trajectories: one text file per body.

Units (SI): position in m, time in s.

Saved file format: one point per line, space separated, no header:

    x y z _ time id 0

where z is always 0 (a plane in 3D), and "_" and the last "0" are written
literally.  This is the same schema as the 3D simulation (sim3d) uses.
"""

import re
from pathlib import Path

DATASET_FOLDER = "Trajectories_dataset"


def save_trajectory(folder, id, xs, ys, times):
    """Write one trajectory to <folder>/trajectory_<id>.txt; return the path.

    xs, ys and times are equal-length sequences (lists or NumPy arrays).
    Each whitespace character in a string id is replaced with an underscore,
    so the id stays a single column.  The folder is created if needed; an
    existing file is overwritten.
    """
    if isinstance(id, str):
        id = re.sub(r"\s", "_", id)
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"trajectory_{id}.txt"
    xs, ys, times = (v.tolist() if hasattr(v, "tolist") else list(v)
                     for v in (xs, ys, times))
    with open(path, "w", encoding="utf-8") as f:
        f.writelines(f"{x} {y} 0 _ {t} {id} 0\n" for x, y, t in zip(xs, ys, times))
    return path

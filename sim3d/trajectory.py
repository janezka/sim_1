"""Saving 3D trajectories: one text file per body.

Units (SI): position in m, time in s.

Saved file format: one point per line, space separated, no header:

    x y z _ time id 0

where "_" and "0" are written literally.
"""

import re
from pathlib import Path

DATASET_FOLDER = "Trajectories_dataset_3d"


def save_trajectory(folder, id, xs, ys, zs, times):
    """Write one trajectory to <folder>/trajectory_<id>.txt; return the path.

    xs, ys, zs and times are equal-length sequences (lists or NumPy arrays).
    Each whitespace character in a string id is replaced with an underscore.
    The folder is created if needed; an existing file is overwritten.
    """
    if isinstance(id, str):
        id = re.sub(r"\s", "_", id)
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"trajectory_{id}.txt"
    xs, ys, zs, times = (v.tolist() if hasattr(v, "tolist") else list(v)
                         for v in (xs, ys, zs, times))
    with open(path, "w", encoding="utf-8") as f:
        f.writelines(f"{x} {y} {z} _ {t} {id} 0\n"
                     for x, y, z, t in zip(xs, ys, zs, times))
    return path

"""sim3d: a minimal 3D gravity simulation package."""

from .box3d import Box3d
from .trajectory import DATASET_FOLDER, save_trajectory
from .vector3 import Vector3

__all__ = ["Box3d", "DATASET_FOLDER", "Vector3", "save_trajectory"]

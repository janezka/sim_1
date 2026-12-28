"""sim3d: a minimal 3D gravity simulation package."""

from .box3d import Box3d
from .config import DEFAULT_CONFIG, Config, load_config
from .trajectory import DATASET_FOLDER, save_trajectory
from .vector3 import Vector3

__all__ = ["Box3d", "Config", "DATASET_FOLDER", "DEFAULT_CONFIG", "Vector3",
           "load_config", "save_trajectory"]

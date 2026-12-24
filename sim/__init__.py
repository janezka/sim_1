"""sim: a small 2D gravity simulation package."""

from .box2d import Box2d
from .config import DEFAULT_CONFIG, Config, ConfigError, load_config
from .constants import G, STANDARD_GRAVITY
from .trajectory import DATASET_FOLDER, save_trajectory
from .vector import Vector

__all__ = [
    "Box2d",
    "Config",
    "ConfigError",
    "DATASET_FOLDER",
    "DEFAULT_CONFIG",
    "G",
    "STANDARD_GRAVITY",
    "Vector",
    "load_config",
    "save_trajectory",
]

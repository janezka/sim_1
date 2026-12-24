"""sim: a small 2D gravity simulation package."""

from .body import Body
from .box2d import Box2d
from .config import DEFAULT_CONFIG, Config, ConfigError, load_config
from .constants import G, STANDARD_GRAVITY
from .point import Point
from .trajectory import DATASET_FOLDER, Trajectory
from .vector import Vector

__all__ = [
    "Body",
    "Box2d",
    "Config",
    "ConfigError",
    "DATASET_FOLDER",
    "DEFAULT_CONFIG",
    "G",
    "Point",
    "STANDARD_GRAVITY",
    "Trajectory",
    "Vector",
    "load_config",
]

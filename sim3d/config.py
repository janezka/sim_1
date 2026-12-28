"""3D simulation configuration: initial state and conditions from a TOML file.

Same layout as the 2D configuration (sim.config), with [x, y, z] vectors:

    [simulation]
    name = "my run"     # free text, ignored (placeholder)
    G = 6.674e-11       # gravitational constant, m³/(kg·s²)
    steps = 100000      # number of steps
    dt = 1.0            # step length, s

    [output]
    record = true                       # record trajectories
    record_every = 400                  # ... after every 400th step only
    folder = "Trajectories_dataset_3d"  # where to save them

    [[bodies]]
    position = [20.0, 0.0, 0.0]         # m
    mass = 300.0                        # kg
    velocity = [0.0, 0.002, 0.0]        # m/s

A body without "velocity" starts at rest ("vo" is 2D only).  Unknown
sections or keys are reported as errors, so typos do not go unnoticed.
"""

import tomllib
from dataclasses import dataclass, field

from sim.config import ConfigError, _number, _only_keys, _table, _whole
from sim.constants import G as REAL_G

from .box3d import Box3d
from .trajectory import DATASET_FOLDER
from .vector3 import Vector3

DEFAULT_CONFIG = "sim3d_config.toml"


@dataclass
class BodyConfig:
    position: Vector3
    mass: float = 1.0
    velocity: Vector3 = field(default_factory=lambda: Vector3(0, 0, 0))


@dataclass
class Config:
    bodies: list
    G: float = REAL_G
    steps: int = 1000
    dt: float = 1.0
    record: bool = True
    record_every: int = 1
    folder: str = DATASET_FOLDER

    def make_box(self):
        """A new Box3d holding the bodies of this configuration."""
        return Box3d(positions=[tuple(b.position) for b in self.bodies],
                     masses=[b.mass for b in self.bodies],
                     velocities=[tuple(b.velocity) for b in self.bodies],
                     G=self.G, record=self.record,
                     record_every=self.record_every)


def load_config(path=DEFAULT_CONFIG):
    """Read and check a TOML configuration file; return a Config."""
    try:
        with open(path, "rb") as f:
            data = tomllib.load(f)
    except FileNotFoundError:
        raise ConfigError(f"configuration file not found: {path}") from None
    except tomllib.TOMLDecodeError as e:
        raise ConfigError(f"{path}: invalid TOML: {e}") from None
    return parse_config(data, source=str(path))


def parse_config(data, source="config"):
    """Check a dict (as read from TOML) and turn it into a Config."""
    _only_keys(data, {"simulation", "output", "bodies"}, source)
    sim = _table(data, "simulation", source)
    out = _table(data, "output", source)
    # "name" is a placeholder: allowed in the file, but not used.
    _only_keys(sim, {"name", "G", "steps", "dt"}, f"{source} [simulation]")
    _only_keys(out, {"record", "record_every", "folder"}, f"{source} [output]")

    config = Config(bodies=_bodies(data, source))
    if "G" in sim:
        config.G = _number(sim["G"], f"{source} [simulation] G", min_value=0)
    if "steps" in sim:
        config.steps = _whole(sim["steps"], f"{source} [simulation] steps", 0)
    if "dt" in sim:
        config.dt = _number(sim["dt"], f"{source} [simulation] dt", positive=True)
    if "record" in out:
        if not isinstance(out["record"], bool):
            raise ConfigError(f"{source} [output] record: "
                              f"must be true or false, got {out['record']!r}")
        config.record = out["record"]
    if "record_every" in out:
        config.record_every = _whole(out["record_every"],
                                     f"{source} [output] record_every", 1)
    if "folder" in out:
        if not isinstance(out["folder"], str) or not out["folder"]:
            raise ConfigError(f"{source} [output] folder: "
                              f"must be a non-empty string, got {out['folder']!r}")
        config.folder = out["folder"]
    return config


def _bodies(data, source):
    bodies = data.get("bodies")
    if not isinstance(bodies, list) or not bodies:
        raise ConfigError(f"{source}: at least one [[bodies]] entry is required")
    result = []
    for i, b in enumerate(bodies, 1):
        where = f"{source} body {i}"
        if not isinstance(b, dict):
            raise ConfigError(f"{where}: must be a table")
        _only_keys(b, {"position", "mass", "velocity"}, where)
        if "position" not in b:
            raise ConfigError(f"{where}: position is required")
        body = BodyConfig(position=_vector3(b["position"], f"{where} position"))
        if "mass" in b:
            body.mass = _number(b["mass"], f"{where} mass", positive=True)
        if "velocity" in b:
            body.velocity = _vector3(b["velocity"], f"{where} velocity")
        result.append(body)
    return result


def _vector3(value, where):
    if not isinstance(value, list) or len(value) != 3:
        raise ConfigError(f"{where}: must be [x, y, z], got {value!r}")
    x, y, z = (_number(v, where) for v in value)
    return Vector3(x, y, z)

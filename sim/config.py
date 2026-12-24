"""Simulation configuration: initial state and conditions from a TOML file.

Example (all sections and keys except [[bodies]] position are optional):

    [simulation]
    name = "my run"     # free text, ignored (placeholder)
    G = 6.674e-7        # gravitational constant, m³/(kg·s²)
    steps = 99000       # number of steps
    dt = 1.0            # step length, s

    [output]
    record = true                    # record trajectories
    record_every = 1000              # ... after every 1000th step only
    folder = "Trajectories_dataset"  # where to save them

    [[bodies]]
    position = [3.0, 4.0]            # m
    mass = 10.0                      # kg
    velocity = [-4.16e-4, 3.12e-4]   # m/s

    [[bodies]]
    position = [-3.0, -4.0]
    vo = 5e-4                        # orbital speed, m/s (see below)

A body's start velocity is its "velocity" if given.  Otherwise, if "vo" is
given, it moves at speed vo along the tangent of the circle around the
centre of mass of all bodies: counter-clockwise for vo > 0, clockwise for
vo < 0.  A body exactly at the centre of mass has no tangent and starts at
rest.  With neither key, the body starts at rest.

Unknown sections or keys are reported as errors, so typos do not go unnoticed.
"""

import tomllib
from dataclasses import dataclass, field

from .box2d import Box2d
from .constants import G as REAL_G
from .trajectory import DATASET_FOLDER
from .vector import Vector

DEFAULT_CONFIG = "sim_config.toml"


class ConfigError(ValueError):
    """The configuration file is missing values or has invalid ones."""


@dataclass
class BodyConfig:
    position: Vector
    mass: float = 1.0
    velocity: Vector = field(default_factory=lambda: Vector(0, 0))
    vo: float | None = None          # orbital speed from the file, if any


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
        """A new Box2d holding the bodies of this configuration."""
        return Box2d(positions=[tuple(b.position) for b in self.bodies],
                     masses=[b.mass for b in self.bodies],
                     velocities=[tuple(b.velocity) for b in self.bodies],
                     G=self.G, record=self.record,
                     record_every=self.record_every)


# ------------------------------------------------------------- loading ----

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
    orbiting = []                        # bodies whose velocity comes from vo
    for i, b in enumerate(bodies, 1):
        where = f"{source} body {i}"
        if not isinstance(b, dict):
            raise ConfigError(f"{where}: must be a table")
        _only_keys(b, {"position", "mass", "velocity", "vo"}, where)
        if "position" not in b:
            raise ConfigError(f"{where}: position is required")
        body = BodyConfig(position=_vector(b["position"], f"{where} position"))
        if "mass" in b:
            body.mass = _number(b["mass"], f"{where} mass", positive=True)
        if "velocity" in b:
            body.velocity = _vector(b["velocity"], f"{where} velocity")
        if "vo" in b:
            body.vo = _number(b["vo"], f"{where} vo")
        result.append(body)
        if "velocity" not in b and body.vo is not None:
            orbiting.append(body)
    if orbiting:
        _apply_orbital_speeds(result, orbiting)
    return result


def _apply_orbital_speeds(bodies, orbiting):
    """Give each orbiting body speed vo along its tangent around the centre of mass.

    The centre of mass is taken over all bodies.  The tangent is the
    direction from the centre to the body turned 90° counter-clockwise.
    """
    total = sum(b.mass for b in bodies)
    center = sum((b.position * b.mass for b in bodies), Vector(0, 0)) / total
    for body in orbiting:
        r = body.position - center
        if r == Vector(0, 0):
            continue                     # at the centre: no tangent, stays at rest
        tangent = Vector(-r.y, r.x).normalize()
        body.velocity = tangent * body.vo


def _table(data, name, source):
    table = data.get(name, {})
    if not isinstance(table, dict):
        raise ConfigError(f"{source}: [{name}] must be a table")
    return table


def _only_keys(table, allowed, where):
    unknown = sorted(set(table) - allowed)
    if unknown:
        raise ConfigError(f"{where}: unknown key(s) {', '.join(unknown)}; "
                          f"allowed: {', '.join(sorted(allowed))}")


def _number(value, where, positive=False, min_value=None):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ConfigError(f"{where}: must be a number, got {value!r}")
    if positive and value <= 0:
        raise ConfigError(f"{where}: must be > 0, got {value!r}")
    if min_value is not None and value < min_value:
        raise ConfigError(f"{where}: must be >= {min_value}, got {value!r}")
    return float(value)


def _whole(value, where, min_value):
    if isinstance(value, bool) or not isinstance(value, int) or value < min_value:
        raise ConfigError(f"{where}: must be a whole number >= {min_value}, "
                          f"got {value!r}")
    return value


def _vector(value, where):
    if not isinstance(value, list) or len(value) != 2:
        raise ConfigError(f"{where}: must be [x, y], got {value!r}")
    x, y = (_number(v, where) for v in value)
    return Vector(x, y)

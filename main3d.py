"""Run the 3D simulation described in a configuration file.

Usage:
    python main3d.py [config]        (default: sim3d_config.toml)
"""

import argparse

from sim.config import ConfigError
from sim.tasklog import log_end, log_start
from sim3d.config import DEFAULT_CONFIG, load_config


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run the 3D gravity simulation.")
    parser.add_argument("config", nargs="?", default=DEFAULT_CONFIG,
                        help=f"TOML configuration file (default {DEFAULT_CONFIG})")
    args = parser.parse_args()

    try:
        cfg = load_config(args.config)
    except ConfigError as e:
        parser.error(str(e))

    log_start(args.config, cfg.folder if cfg.record else "none")

    s = cfg.make_box()

    print(s)
    print(s.describe())

    s.run(cfg.steps, cfg.dt)

    print(s, "total momentum:", s.total_momentum())
    print(s.describe())

    if cfg.record:
        for path in s.save_trajectories(cfg.folder):
            print("saved", path)

    log_end(args.config)

"""Run the simulation described in a configuration file.

Usage:
    python main.py [config]        (default: sim_config.toml)
"""

import argparse

from sim import DEFAULT_CONFIG, ConfigError, load_config


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run the 2D gravity simulation.")
    parser.add_argument("config", nargs="?", default=DEFAULT_CONFIG,
                        help=f"TOML configuration file (default {DEFAULT_CONFIG})")
    args = parser.parse_args()

    try:
        cfg = load_config(args.config)
    except ConfigError as e:
        parser.error(str(e))

    s = cfg.make_box()

    print( s , *s.bodies )

    for _ in range(cfg.steps):
        s.step(cfg.dt)

    print( s, s.total_momentum() , *s.bodies )

    if cfg.record:
        for path in s.save_trajectories(cfg.folder):
            print("saved", path)

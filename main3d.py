"""Run the simulation described in a configuration file.

Usage:
    python main.py [config]        (default: sim_config.toml)
"""

import argparse

from sim3d import Box3d

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run the 3D gravity simulation.")

    s = Box3d(positions=[[0, 0, 0],[20, 0, 0]],
                     masses=[2e6, 3e2],
                     velocities=[[0, -9e-8, 0],[0, 0.002, 0]],record=True,record_every=400)


    print(s)
    print(s, s.describe())

    s.run(4_999_999, 1)

    print(s, "total momentum:", s.total_momentum())
    print(s, s.describe())

    for path in s.save_trajectories("Trajectories_dataset_3d"):
        print("saved", path)

    # if cfg.record:
    #     for path in s.save_trajectories(cfg.folder):
    #         print("saved", path)

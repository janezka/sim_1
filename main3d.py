"""Run the simulation described in a configuration file.

Usage:
    python main.py [config]        (default: sim_config.toml)
"""

import argparse

from sim3d import Box3d

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run the 3D gravity simulation.")

    s = Box3d(positions=[[0, 0, 0],[1, 0, 0]],
                     masses=[10,0.1],
                     velocities=[[0, 0, 0],[0, -1, 0]],record=True,record_every=100)


    print(s)
    print(s, s.describe())

    s.run(199_999, 1)

    print(s, "total momentum:", s.total_momentum())
    print(s, s.describe())

    for path in s.save_trajectories("Trajectories_dataset_3d"):
        print("saved", path)

    # if cfg.record:
    #     for path in s.save_trajectories(cfg.folder):
    #         print("saved", path)

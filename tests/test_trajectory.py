import tempfile
import unittest
from pathlib import Path

import numpy as np

from sim import DATASET_FOLDER, save_trajectory


class TestSaveTrajectory(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.folder = Path(self.tmp.name) / "Trajectories_dataset"

    def tearDown(self):
        self.tmp.cleanup()

    def lines(self, path):
        return path.read_text(encoding="utf-8").splitlines()

    def test_default_folder_name(self):
        self.assertEqual(DATASET_FOLDER, "Trajectories_dataset")

    def test_writes_schema_x_y_z_underscore_time_id_0(self):
        path = save_trajectory(self.folder, 3, [0.0, 1.5], [0.0, -2.25], [0.0, 0.5])
        self.assertEqual(path, self.folder / "trajectory_3.txt")
        self.assertEqual(self.lines(path),
                         ["0.0 0.0 0 _ 0.0 3 0",
                          "1.5 -2.25 0 _ 0.5 3 0"])

    def test_numpy_arrays_print_like_python_floats(self):
        path = save_trajectory(self.folder, 1, np.array([0.1 + 0.2]),
                               np.array([1e-20]), np.array([3.0]))
        self.assertEqual(self.lines(path), ["0.30000000000000004 1e-20 0 _ 3.0 1 0"])

    def test_creates_folder(self):
        self.assertFalse(self.folder.exists())
        save_trajectory(self.folder, 1, [], [], [])
        self.assertTrue(self.folder.is_dir())

    def test_empty_trajectory_writes_empty_file(self):
        path = save_trajectory(self.folder, 1, [], [], [])
        self.assertEqual(path.read_text(encoding="utf-8"), "")

    def test_overwrites_existing_file(self):
        save_trajectory(self.folder, 1, [1], [1], [0])
        path = save_trajectory(self.folder, 1, [2], [2], [1])
        self.assertEqual(self.lines(path), ["2 2 0 _ 1 1 0"])

    def test_floats_round_trip(self):
        path = save_trajectory(self.folder, 1, [0.1 + 0.2], [1 / 3], [2 / 3])
        line = path.read_text(encoding="utf-8").split()
        self.assertEqual(float(line[0]), 0.1 + 0.2)
        self.assertEqual(float(line[1]), 1 / 3)
        self.assertEqual(float(line[2]), 0.0)                      # z
        self.assertEqual(float(line[4]), 2 / 3)

    def test_string_id_is_kept(self):
        path = save_trajectory(self.folder, "earth", [1], [2], [0])
        self.assertEqual(path.name, "trajectory_earth.txt")

    def test_whitespace_in_id_becomes_underscores(self):
        path = save_trajectory(self.folder, "red planet", [1], [2], [0])
        self.assertEqual(path.name, "trajectory_red_planet.txt")
        self.assertEqual(path.read_text(encoding="utf-8").split(),
                         ["1", "2", "0", "_", "0", "red_planet", "0"])
        path = save_trajectory(self.folder, "a\tb\nc\u00a0d", [], [], [])
        self.assertEqual(path.name, "trajectory_a_b_c_d.txt")


if __name__ == "__main__":
    unittest.main()

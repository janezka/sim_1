import math
import tempfile
import unittest

import numpy as np

from sim import G
from sim3d import Box3d, Vector3, save_trajectory


class TestBox3dConstruction(unittest.TestCase):
    def test_empty_box(self):
        box = Box3d()
        self.assertEqual(len(box), 0)
        box.step()

    def test_arrays_and_defaults(self):
        box = Box3d([(0, 0, 0), (1, 2, 3)])
        self.assertEqual(box.pos.shape, (2, 3))
        self.assertEqual(box.mass.tolist(), [1, 1])
        self.assertEqual(box.vel.tolist(), [[0, 0, 0], [0, 0, 0]])

    def test_describe(self):
        box = Box3d([(1, 2, 3), (0, 0, 0)], masses=[4, 1],
                    velocities=[(5, 6, 7), (0, 0, 0)])
        self.assertEqual(box.describe().splitlines(),
                         ["body 1: position=(1.0, 2.0, 3.0), "
                          "velocity=(5.0, 6.0, 7.0), mass=4.0",
                          "body 2: position=(0.0, 0.0, 0.0), "
                          "velocity=(0.0, 0.0, 0.0), mass=1.0"])
        self.assertEqual(Box3d().describe(), "")

    def test_wrong_shapes_and_masses_rejected(self):
        for kwargs in ({"positions": [(0, 0)]},
                       {"positions": [(0, 0, 0)], "masses": [1, 2]},
                       {"positions": [(0, 0, 0)], "velocities": [(1, 1)]},
                       {"positions": [(0, 0, 0)], "masses": [0]},
                       {"record_every": 0}):
            with self.assertRaises(ValueError, msg=kwargs):
                Box3d(**kwargs)


class TestMotion(unittest.TestCase):
    def test_straight_line_without_gravity(self):
        box = Box3d([(0, 0, 0)], velocities=[(1, 2, 3)], G=0)
        box.run(4, 0.5)
        self.assertEqual(box.time, 2)
        self.assertEqual(box.pos.tolist(), [[2, 4, 6]])

    def test_matches_pairwise_sum(self):
        rng = np.random.default_rng(1)
        pos = rng.uniform(-100, 100, (6, 3))
        mass = rng.uniform(1, 10, 6)
        acc = Box3d(pos, masses=mass, G=1.0).accelerations()
        for i in range(6):
            expected = np.zeros(3)
            for j in range(6):
                if i != j:
                    d = pos[j] - pos[i]
                    expected += mass[j] * d / np.linalg.norm(d) ** 3
            np.testing.assert_allclose(acc[i], expected, rtol=1e-12)

    def test_inverse_square_along_z(self):
        acc = Box3d([(0, 0, 0), (0, 0, 2)], masses=[1, 1e9]).accelerations()
        self.assertAlmostEqual(acc[0, 2], G * 1e9 / 4)
        self.assertEqual(acc[0, :2].tolist(), [0, 0])

    def test_bodies_at_same_spot_do_not_crash(self):
        box = Box3d([(1, 1, 1), (1, 1, 1)])
        self.assertEqual(box.accelerations().tolist(), [[0, 0, 0]] * 2)
        box.step()
        self.assertTrue(math.isfinite(box.potential_energy()))

    def test_tilted_circular_orbit_conserves_everything(self):
        M, r = 1e12, 10.0
        v = math.sqrt(G * M / r)
        period = 2 * math.pi * r / v
        # Orbit in a plane tilted 30° about the x axis.
        tilt = math.radians(30)
        vel = (0, v * math.cos(tilt), v * math.sin(tilt))
        box = Box3d([(0, 0, 0), (r, 0, 0)], masses=[M, 1],
                    velocities=[(0, 0, 0), vel], record=False)
        e0, p0, l0 = box.total_energy(), box.total_momentum(), box.angular_momentum()
        box.run(10000, period / 10000)
        sat = Vector3(*box.pos[1]) - Vector3(*box.pos[0])
        self.assertLess(abs(abs(sat) - r), 0.01 * r)            # on its circle
        self.assertLess(abs(sat - Vector3(r, 0, 0)), 0.05 * r)  # back at start
        normal = Vector3(0, -math.sin(tilt), math.cos(tilt))
        self.assertAlmostEqual(sat * normal, 0, delta=1e-6 * r)  # stays in plane
        self.assertLess(abs((box.total_energy() - e0) / e0), 1e-3)
        self.assertLess(abs(box.total_momentum() - p0), 1e-9)
        self.assertLess(abs(box.angular_momentum() - l0), 1e-6 * abs(l0))

    def test_center_of_mass(self):
        box = Box3d([(0, 0, 0), (3, 3, 3)], masses=[2, 1])
        self.assertEqual(box.center_of_mass(), Vector3(1, 1, 1))
        with self.assertRaises(ValueError):
            Box3d().center_of_mass()


class TestRecording(unittest.TestCase):
    def test_records_start_and_every_nth_step(self):
        box = Box3d([(0, 0, 0)], velocities=[(1, 0, -1)], G=0, record_every=3)
        box.run(10)
        self.assertEqual(box.recorded_times.tolist(), [0, 3, 6, 9])
        self.assertEqual(box.recorded_positions[:, 0].tolist(),
                         [[0, 0, 0], [3, 0, -3], [6, 0, -6], [9, 0, -9]])

    def test_record_false(self):
        box = Box3d([(0, 0, 0)], G=0, record=False)
        box.run(3)
        self.assertEqual(box.recorded_positions.shape, (0, 1, 3))

    def test_save_format_x_y_z_underscore_time_id_0(self):
        box = Box3d([(0, 0, 0), (1, 1, 1)], velocities=[(1, 2, 3), (0, 0, 0)], G=0)
        box.step()
        with tempfile.TemporaryDirectory() as tmp:
            paths = box.save_trajectories(tmp)
            self.assertEqual([p.name for p in paths],
                             ["trajectory_1.txt", "trajectory_2.txt"])
            self.assertEqual(paths[0].read_text(encoding="utf-8").splitlines(),
                             ["0.0 0.0 0.0 _ 0.0 1 0",
                              "1.0 2.0 3.0 _ 1.0 1 0"])

    def test_save_trajectory_cleans_id(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = save_trajectory(tmp, "red planet", [1], [2], [3], [0])
            self.assertEqual(path.name, "trajectory_red_planet.txt")
            self.assertEqual(path.read_text(encoding="utf-8"),
                             "1 2 3 _ 0 red_planet 0\n")


if __name__ == "__main__":
    unittest.main()

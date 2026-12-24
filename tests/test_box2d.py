import math
import tempfile
import unittest

import numpy as np

from sim import G, STANDARD_GRAVITY, Box2d, Vector


def xy(arr):
    """Array of [x, y] rows as a list of tuples, for easy comparison."""
    return [tuple(row) for row in np.asarray(arr).tolist()]


class TestBox2dConstruction(unittest.TestCase):
    def test_new_box_is_empty(self):
        box = Box2d()
        self.assertEqual(len(box), 0)
        self.assertEqual(box.time, 0)
        box.step()                                   # nothing to move, no crash

    def test_arrays_and_defaults(self):
        box = Box2d([(0, 0), (1, 2)])
        self.assertEqual(len(box), 2)
        self.assertEqual(box.pos.shape, (2, 2))
        self.assertEqual(box.mass.tolist(), [1.0, 1.0])
        self.assertEqual(xy(box.vel), [(0, 0), (0, 0)])

    def test_inputs_are_copied(self):
        positions = np.array([[0.0, 0.0]])
        box = Box2d(positions)
        positions[0, 0] = 99
        self.assertEqual(box.pos[0, 0], 0)

    def test_wrong_shapes_rejected(self):
        with self.assertRaises(ValueError):
            Box2d([(0, 0, 0)])
        with self.assertRaises(ValueError):
            Box2d([(0, 0)], masses=[1, 2])
        with self.assertRaises(ValueError):
            Box2d([(0, 0)], velocities=[(0, 0), (1, 1)])

    def test_mass_must_be_positive(self):
        for bad in (0, -1):
            with self.assertRaises(ValueError):
                Box2d([(0, 0)], masses=[bad])

    def test_center_of_mass_of_empty_box_raises(self):
        with self.assertRaises(ValueError):
            Box2d().center_of_mass()

    def test_describe(self):
        box = Box2d([(1, 2)], masses=[3], velocities=[(4, 5)])
        self.assertEqual(box.describe(),
                         "body 1: position=(1.0, 2.0) m, "
                         "velocity=(4.0, 5.0) m/s, mass=3.0 kg")


class TestTrajectoryRecording(unittest.TestCase):
    def setUp(self):
        self.box = Box2d([(0, 0), (5, 5)], velocities=[(1, 0), (0, -1)], G=0)

    def body(self, i, box=None):
        """Recorded (x, y) positions of body i."""
        return xy((box or self.box).recorded_positions[:, i])

    def test_start_is_recorded(self):
        self.assertEqual(self.box.recorded_times.tolist(), [0])
        self.assertEqual(self.body(0), [(0, 0)])
        self.assertEqual(self.body(1), [(5, 5)])

    def test_every_step_records_every_body(self):
        for _ in range(3):
            self.box.step(0.5)
        self.assertEqual(self.box.recorded_times.tolist(), [0, 0.5, 1.0, 1.5])
        self.assertEqual(self.body(0), [(0, 0), (0.5, 0), (1, 0), (1.5, 0)])
        self.assertEqual(self.body(1), [(5, 5), (5, 4.5), (5, 4), (5, 3.5)])

    def test_run_gives_same_record_as_steps(self):
        other = Box2d([(0, 0), (5, 5)], velocities=[(1, 0), (0, -1)], G=0)
        for _ in range(50):
            self.box.step(0.5)
        other.run(50, 0.5)
        self.assertEqual(self.box.recorded_times.tolist(),
                         other.recorded_times.tolist())
        self.assertEqual(self.box.recorded_positions.tolist(),
                         other.recorded_positions.tolist())

    def test_buffer_grows_past_initial_size(self):
        for _ in range(100):
            self.box.step()
        self.assertEqual(len(self.box.recorded_times), 101)
        self.assertEqual(self.body(0)[-1], (100, 0))

    def test_recorded_positions_are_copies(self):
        self.box.pos[0, 0] = 100           # change the live position in place
        self.assertEqual(self.body(0), [(0, 0)])

    def test_save_trajectories_writes_one_file_per_body(self):
        self.box.step()
        with tempfile.TemporaryDirectory() as tmp:
            paths = self.box.save_trajectories(tmp)
            self.assertEqual([p.name for p in paths],
                             ["trajectory_1.txt", "trajectory_2.txt"])
            self.assertEqual(paths[0].read_text(encoding="utf-8").splitlines(),
                             ["0.0 0.0 _ 0.0 1 0",
                              "1.0 0.0 _ 1.0 1 0"])

    def test_record_false_records_nothing(self):
        box = Box2d([(0, 0)], velocities=[(1, 0)], G=0, record=False)
        box.run(5)
        self.assertEqual(len(box.recorded_times), 0)
        self.assertEqual(box.recorded_positions.shape, (0, 1, 2))

    def test_record_every_nth_step(self):
        for use_run in (False, True):
            box = Box2d([(0, 0)], velocities=[(1, 0)], G=0, record_every=3)
            if use_run:
                box.run(10)
            else:
                for _ in range(10):
                    box.step()
            self.assertEqual(box.recorded_times.tolist(), [0, 3, 6, 9])
            self.assertEqual(self.body(0, box), [(0, 0), (3, 0), (6, 0), (9, 0)])
            self.assertEqual(box.step_count, 10)

    def test_run_in_parts_matches_one_run(self):
        a = Box2d([(0, 0)], velocities=[(1, 0)], G=0, record_every=3)
        b = Box2d([(0, 0)], velocities=[(1, 0)], G=0, record_every=3)
        a.run(10)
        b.run(4)
        b.run(6)
        self.assertEqual(a.recorded_times.tolist(), b.recorded_times.tolist())

    def test_record_every_counts_steps_not_time(self):
        box = Box2d([(0, 0)], G=0, record_every=2)
        box.run(4, 0.5)
        self.assertEqual(box.recorded_times.tolist(), [0, 1.0, 2.0])

    def test_record_every_default_is_every_step(self):
        self.assertEqual(Box2d(G=0).record_every, 1)

    def test_record_every_must_be_positive_whole_number(self):
        for bad in (0, -1, 2.5, True, "3"):
            with self.assertRaises(ValueError):
                Box2d(record_every=bad)


class TestBox2dWithoutGravity(unittest.TestCase):
    """With G=0 and no field, bodies move in straight lines."""

    def setUp(self):
        self.box = Box2d([(0, 0), (10, 0)], masses=[2, 1],
                         velocities=[(1, 0), (-1, 1)], G=0)

    def test_step_moves_bodies_and_advances_time(self):
        for _ in range(3):
            self.box.step(0.5)
        self.assertEqual(self.box.time, 1.5)
        self.assertEqual(xy(self.box.pos), [(1.5, 0), (8.5, 1.5)])

    def test_default_step_is_one_second(self):
        self.box.step()
        self.assertEqual(self.box.time, 1)
        self.assertEqual(xy(self.box.pos)[0], (1, 0))

    def test_total_mass(self):
        self.assertEqual(self.box.total_mass(), 3)

    def test_total_momentum(self):
        self.assertEqual(self.box.total_momentum(), Vector(1, 1))

    def test_center_of_mass(self):
        self.assertEqual(self.box.center_of_mass(), Vector(10 / 3, 0))

    def test_kinetic_energy(self):
        self.assertEqual(self.box.kinetic_energy(), 0.5 * 2 * 1 + 0.5 * 1 * 2)

    def test_no_acceleration(self):
        self.assertEqual(xy(self.box.accelerations()), [(0, 0), (0, 0)])


class TestUniformField(unittest.TestCase):
    def test_dropped_ball(self):
        earth = Box2d([(0, 100)], masses=[0.5], G=0,
                      field=(0, -STANDARD_GRAVITY))
        earth.run(1000, 0.001)
        self.assertEqual(Vector(*earth.vel[0]), Vector(0, -STANDARD_GRAVITY))
        self.assertAlmostEqual(earth.pos[0, 1], 100 - STANDARD_GRAVITY / 2,
                               delta=0.01)

    def test_potential_energy_is_m_g_h(self):
        earth = Box2d([(0, 10)], masses=[2], G=0, field=(0, -STANDARD_GRAVITY))
        self.assertAlmostEqual(earth.potential_energy(),
                               2 * STANDARD_GRAVITY * 10)


class TestMutualGravity(unittest.TestCase):
    def test_two_masses_attract_equally_and_oppositely(self):
        pair = Box2d([(-1, 0), (1, 0)], masses=[1e9, 1e9])
        pair.step()
        a, b = pair.vel
        self.assertGreater(a[0], 0)
        self.assertLess(b[0], 0)
        self.assertEqual(Vector(*a), -Vector(*b))

    def test_acceleration_follows_inverse_square_law(self):
        pair = Box2d([(0, 0), (2, 0)], masses=[1, 1e9])
        acc = pair.accelerations()[0]
        self.assertAlmostEqual(acc[0], G * 1e9 / 2 ** 2)
        self.assertEqual(acc[1], 0)

    def test_softening(self):
        pair = Box2d([(0, 0), (3, 0)], masses=[1, 1e9], softening=4)
        acc = pair.accelerations()[0]
        self.assertAlmostEqual(acc[0], G * 1e9 * 3 / 5 ** 3)   # r_soft = 5

    def test_matches_pairwise_sum(self):
        rng = np.random.default_rng(1)
        pos = rng.uniform(-100, 100, (7, 2))
        mass = rng.uniform(1, 10, 7)
        acc = Box2d(pos, masses=mass, G=1.0, field=(0.5, -1)).accelerations()
        for i in range(7):
            expected = np.array([0.5, -1.0])
            for j in range(7):
                if i != j:
                    d = pos[j] - pos[i]
                    expected += mass[j] * d / np.hypot(*d) ** 3
            np.testing.assert_allclose(acc[i], expected, rtol=1e-12)

    def test_large_box_is_computed_in_blocks(self):
        import sim.box2d as box2d
        rng = np.random.default_rng(2)
        box = Box2d(rng.uniform(-1, 1, (50, 2)), masses=rng.uniform(1, 2, 50))
        whole = box.accelerations()
        old = box2d._PAIR_BLOCK
        box2d._PAIR_BLOCK = 7 * 50                    # 7 rows at a time
        try:
            np.testing.assert_allclose(box.accelerations(), whole, rtol=1e-12)
        finally:
            box2d._PAIR_BLOCK = old

    def test_potential_energy_of_pair(self):
        pair = Box2d([(0, 0), (0, 2)], masses=[3, 4])
        self.assertAlmostEqual(pair.potential_energy(), -G * 3 * 4 / 2)

    def test_bodies_at_same_spot_do_not_crash(self):
        box = Box2d([(1, 1), (1, 1)])
        self.assertEqual(xy(box.accelerations()), [(0, 0), (0, 0)])
        box.step()
        self.assertTrue(np.isfinite(box.pos).all())
        self.assertTrue(math.isfinite(box.potential_energy()))

    def test_circular_orbit(self):
        M, r = 1e12, 10.0                        # kg, m  (G*M = 66.74 m³/s²)
        v = math.sqrt(G * M / r)                 # circular orbit speed, m/s
        period = 2 * math.pi * r / v             # s
        orbit = Box2d([(0, 0), (r, 0)], masses=[M, 1],
                      velocities=[(0, 0), (0, v)], record=False)
        e0 = orbit.total_energy()
        p0 = orbit.total_momentum()

        orbit.run(10000, period / 10000)

        star, sat = Vector(*orbit.pos[0]), Vector(*orbit.pos[1])
        dist = abs(sat - star)
        drift = abs((orbit.total_energy() - e0) / e0)
        self.assertLess(abs(dist - r), 0.01 * r)                  # on its circle
        self.assertLess(abs(sat - Vector(r, 0)), 0.05 * r)        # back at start
        self.assertLess(drift, 1e-3)                              # energy conserved
        self.assertLess(abs(orbit.total_momentum() - p0), 1e-9)   # momentum conserved


if __name__ == "__main__":
    unittest.main()

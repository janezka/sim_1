import tempfile
import unittest
from pathlib import Path

from draw_trajectories import (bounding_box, colours, load_trajectories,
                               magnify_factor, replay_order, to_screen)


class TestLoad(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.folder = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, name, text):
        (self.folder / name).write_text(text, encoding="utf-8")

    def test_reads_x_y_time_grouped_by_id(self):
        self.write("trajectory_1.txt", "0 0 _ 0.0 1 0\n1.5 -2 _ 1.0 1 0\n")
        self.write("trajectory_2.txt", "5 5 _ 0.0 2 0\n")
        self.assertEqual(load_trajectories(self.folder),
                         {"1": [(0.0, 0.0, 0.0), (1.0, 1.5, -2.0)],
                          "2": [(0.0, 5.0, 5.0)]})

    def test_reads_x_y_z_format_ignoring_z(self):
        self.write("trajectory_1.txt", "0 0 0.0 _ 0.0 1 0\n1.5 -2 7 _ 1.0 1 0\n")
        self.assertEqual(load_trajectories(self.folder),
                         {"1": [(0.0, 0.0, 0.0), (1.0, 1.5, -2.0)]})

    def test_reads_files_saved_by_the_simulation(self):
        from sim import Box2d
        box = Box2d([(0, 0), (5, 5)], velocities=[(1, 0), (0, 0)], G=0)
        box.run(2)
        box.save_trajectories(self.folder)
        self.assertEqual(load_trajectories(self.folder)["1"],
                         [(0.0, 0.0, 0.0), (1.0, 1.0, 0.0), (2.0, 2.0, 0.0)])

    def test_points_sorted_by_time(self):
        self.write("t.txt", "2 2 _ 2.0 a 0\n0 0 _ 0.0 a 0\n1 1 _ 1.0 a 0\n")
        times = [t for t, _, _ in load_trajectories(self.folder)["a"]]
        self.assertEqual(times, [0.0, 1.0, 2.0])

    def test_skips_bad_lines_and_other_files(self):
        self.write("t.txt", "\nbad line\n1 x _ 0 a 0\n1 2 _ 0 a 0\n")
        self.write("notes.md", "1 2 _ 0 b 0\n")
        self.assertEqual(load_trajectories(self.folder), {"a": [(0.0, 1.0, 2.0)]})

    def test_empty_folder(self):
        self.assertEqual(load_trajectories(self.folder), {})


class TestScaling(unittest.TestCase):
    def test_bounding_box(self):
        trajs = {"1": [(0, -1, 2), (1, 3, 0)], "2": [(0, 0, -4)]}
        self.assertEqual(bounding_box(trajs), (-1, -4, 3, 2))

    def test_bounding_box_empty_raises(self):
        with self.assertRaises(ValueError):
            bounding_box({})

    def test_factor_limited_by_tighter_direction(self):
        # 10 m wide, 2 m high into 800x800 with no margin: width limits
        self.assertEqual(magnify_factor((0, 0, 10, 2), 800, 800, margin=0), 80)
        # 2 m wide, 10 m high: height limits
        self.assertEqual(magnify_factor((0, 0, 2, 10), 800, 800, margin=0), 80)

    def test_factor_leaves_margin(self):
        # 10% on each side leaves 640 px for 10 m
        self.assertAlmostEqual(magnify_factor((0, 0, 10, 10), 800, 800, margin=0.1), 64)

    def test_factor_flat_box_uses_other_direction(self):
        self.assertEqual(magnify_factor((0, 5, 10, 5), 800, 600, margin=0), 80)
        self.assertEqual(magnify_factor((5, 0, 5, 10), 800, 600, margin=0), 60)

    def test_factor_single_point(self):
        self.assertEqual(magnify_factor((1, 1, 1, 1), 800, 800), 1.0)

    def test_to_screen_centres_box(self):
        box = (0, 0, 10, 4)
        self.assertEqual(to_screen(5, 2, box, 80), (0, 0))       # centre
        self.assertEqual(to_screen(10, 4, box, 80), (400, 160))  # corner
        self.assertEqual(to_screen(0, 0, box, 80), (-400, -160))

    def test_fitted_data_stays_inside_window(self):
        box = (-3, -4, 3, 4)
        w, h = 800, 600
        s = magnify_factor(box, w, h)
        for x, y in [(-3, -4), (3, 4), (-3, 4), (3, -4)]:
            sx, sy = to_screen(x, y, box, s)
            self.assertLessEqual(abs(sx), w / 2)
            self.assertLessEqual(abs(sy), h / 2)


class TestColoursAndOrder(unittest.TestCase):
    def test_colours_are_distinct(self):
        cs = colours(7)
        self.assertEqual(len(cs), 7)
        self.assertEqual(len(set(cs)), 7)
        for c in cs:
            self.assertTrue(all(0 <= v <= 1 for v in c))

    def test_replay_order_interleaves_by_time(self):
        trajs = {"a": [(0, 0, 0), (2, 1, 1)], "b": [(1, 5, 5)]}
        self.assertEqual([(t, tid) for t, tid, _, _ in replay_order(trajs)],
                         [(0, "a"), (1, "b"), (2, "a")])


if __name__ == "__main__":
    unittest.main()

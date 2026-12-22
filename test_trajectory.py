import tempfile
import unittest
from pathlib import Path

from trajectory import DATASET_FOLDER, Point, Trajectory


class TestPoint(unittest.TestCase):
    def test_stores_x_y_and_time(self):
        p = Point(3, 4, 2.5)
        self.assertEqual(p.x, 3)
        self.assertEqual(p.y, 4)
        self.assertEqual(p.time, 2.5)

    def test_attributes_can_be_changed(self):
        p = Point(3, 4, 2.5)
        p.x, p.y, p.time = 5, 6, 7
        self.assertEqual((p.x, p.y, p.time), (5, 6, 7))

    def test_unknown_attribute_not_allowed(self):
        p = Point(3, 4, 2.5)
        with self.assertRaises(AttributeError):
            p.color = "red"

    def test_repr(self):
        p = Point(3, 4, 2.5)
        self.assertEqual(repr(p), "Point(x=3, y=4, time=2.5)")


class TestTrajectory(unittest.TestCase):
    def test_new_trajectory_is_empty(self):
        self.assertEqual(Trajectory().points, [])

    def test_append_adds_point(self):
        t = Trajectory()
        p = Point(0, 0, 0)
        t.append(p)
        self.assertEqual(t.points, [p])

    def test_append_keeps_order(self):
        t = Trajectory()
        p1 = Point(0, 0, 0)
        p2 = Point(1, 1, 1)
        p3 = Point(2, 0, 2)
        for p in (p1, p2, p3):
            t.append(p)
        self.assertEqual(t.points, [p1, p2, p3])

    def test_given_id_is_kept(self):
        self.assertEqual(Trajectory(id=42).id, 42)
        self.assertEqual(Trajectory(id="earth").id, "earth")

    def test_spaces_in_id_become_underscores(self):
        self.assertEqual(Trajectory(id="my body").id, "my_body")
        self.assertEqual(Trajectory(id=" a  b ").id, "_a__b_")

    def test_all_whitespace_becomes_underscores(self):
        self.assertEqual(Trajectory(id="a\tb\nc\rd\fe\vf").id, "a_b_c_d_e_f")
        self.assertEqual(Trajectory(id="a\u00a0b").id, "a_b")   # no-break space

    def test_saved_file_with_spaced_id(self):
        t = Trajectory(id="red planet")
        t.append(Point(1, 2, 0))
        with tempfile.TemporaryDirectory() as tmp:
            path = t.save(tmp)
            self.assertEqual(path.name, "trajectory_red_planet.txt")
            self.assertEqual(path.read_text(encoding="utf-8").split(),
                             ["1", "2", "_", "0", "red_planet", "0"])

    def test_automatic_ids_are_unique(self):
        ids = [Trajectory().id for _ in range(5)]
        self.assertEqual(len(set(ids)), 5)

    def test_automatic_ids_increase(self):
        a, b = Trajectory(), Trajectory()
        self.assertEqual(b.id, a.id + 1)

    def test_repr(self):
        t = Trajectory(id=7)
        t.append(Point(0, 0, 0))
        self.assertEqual(repr(t), "Trajectory(id=7, points=1)")

    def test_trajectories_do_not_share_points(self):
        a, b = Trajectory(), Trajectory()
        a.append(Point(0, 0, 0))
        self.assertEqual(b.points, [])


class TestTrajectorySave(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.folder = Path(self.tmp.name) / "Trajectories_dataset"

    def tearDown(self):
        self.tmp.cleanup()

    def test_default_folder_name(self):
        self.assertEqual(DATASET_FOLDER, "Trajectories_dataset")

    def test_writes_schema_x_y_underscore_time_id_0(self):
        t = Trajectory(id=3)
        t.append(Point(0.0, 0.0, 0.0))
        t.append(Point(1.5, -2.25, 0.5))
        path = t.save(self.folder)
        self.assertEqual(path, self.folder / "trajectory_3.txt")
        self.assertEqual(path.read_text(encoding="utf-8").splitlines(),
                         ["0.0 0.0 _ 0.0 3 0",
                          "1.5 -2.25 _ 0.5 3 0"])

    def test_creates_folder(self):
        self.assertFalse(self.folder.exists())
        Trajectory(id=1).save(self.folder)
        self.assertTrue(self.folder.is_dir())

    def test_empty_trajectory_writes_empty_file(self):
        path = Trajectory(id=1).save(self.folder)
        self.assertEqual(path.read_text(encoding="utf-8"), "")

    def test_overwrites_existing_file(self):
        t = Trajectory(id=1)
        t.append(Point(1, 1, 0))
        t.save(self.folder)
        t.points = [Point(2, 2, 1)]
        path = t.save(self.folder)
        self.assertEqual(path.read_text(encoding="utf-8").splitlines(),
                         ["2 2 _ 1 1 0"])

    def test_floats_round_trip(self):
        t = Trajectory(id=1)
        t.append(Point(0.1 + 0.2, 1 / 3, 2 / 3))
        line = t.save(self.folder).read_text(encoding="utf-8").split()
        self.assertEqual(float(line[0]), 0.1 + 0.2)
        self.assertEqual(float(line[1]), 1 / 3)
        self.assertEqual(float(line[3]), 2 / 3)


if __name__ == "__main__":
    unittest.main()

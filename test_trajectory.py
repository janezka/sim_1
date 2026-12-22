import unittest

from trajectory import Point, Trajectory
from vectors import Vector


class TestPoint(unittest.TestCase):
    def test_stores_position_and_time(self):
        p = Point(Vector(3, 4), 2.5)
        self.assertEqual(p.position, Vector(3, 4))
        self.assertEqual(p.time, 2.5)

    def test_repr(self):
        p = Point(Vector(3, 4), 2.5)
        self.assertEqual(repr(p), "Point(position=Vector(3, 4), time=2.5)")


class TestTrajectory(unittest.TestCase):
    def test_new_trajectory_is_empty(self):
        self.assertEqual(Trajectory().points, [])

    def test_append_adds_point(self):
        t = Trajectory()
        p = Point(Vector(0, 0), 0)
        t.append(p)
        self.assertEqual(t.points, [p])

    def test_append_keeps_order(self):
        t = Trajectory()
        p1 = Point(Vector(0, 0), 0)
        p2 = Point(Vector(1, 1), 1)
        p3 = Point(Vector(2, 0), 2)
        for p in (p1, p2, p3):
            t.append(p)
        self.assertEqual(t.points, [p1, p2, p3])

    def test_trajectories_do_not_share_points(self):
        a, b = Trajectory(), Trajectory()
        a.append(Point(Vector(0, 0), 0))
        self.assertEqual(b.points, [])


if __name__ == "__main__":
    unittest.main()

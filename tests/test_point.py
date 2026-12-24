import unittest

from sim import Point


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


if __name__ == "__main__":
    unittest.main()

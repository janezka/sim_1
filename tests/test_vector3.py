import math
import unittest

from sim3d import Vector3


class TestVector3(unittest.TestCase):
    def test_defaults_to_origin(self):
        self.assertEqual(Vector3(), Vector3(0, 0, 0))

    def test_repr_and_str(self):
        self.assertEqual(repr(Vector3(1, 2, 3)), "Vector3(1, 2, 3)")
        self.assertEqual(str(Vector3(1, -2, 3)), "1i - 2j + 3k")

    def test_subscript_and_len(self):
        v = Vector3(1, 2, 3)
        self.assertEqual((v[0], v[1], v[2], v[-1]), (1, 2, 3, 3))
        self.assertEqual(len(v), 3)
        self.assertEqual(tuple(v), (1, 2, 3))

    def test_arithmetic(self):
        a, b = Vector3(1, 2, 3), Vector3(4, 5, 6)
        self.assertEqual(a + b, Vector3(5, 7, 9))
        self.assertEqual(b - a, Vector3(3, 3, 3))
        self.assertEqual(a * 2, Vector3(2, 4, 6))
        self.assertEqual(2 * a, Vector3(2, 4, 6))
        self.assertEqual(b / 2, Vector3(2, 2.5, 3))
        self.assertEqual(-a, Vector3(-1, -2, -3))

    def test_dot_product(self):
        a, b = Vector3(1, 2, 3), Vector3(4, 5, 6)
        self.assertEqual(a * b, 32)
        self.assertEqual(a.dot(b), 32)

    def test_cross_product(self):
        i, j, k = Vector3(1, 0, 0), Vector3(0, 1, 0), Vector3(0, 0, 1)
        self.assertEqual(i.cross(j), k)
        self.assertEqual(j.cross(k), i)
        self.assertEqual(k.cross(i), j)
        self.assertEqual(j.cross(i), -k)
        a, b = Vector3(1, 2, 3), Vector3(-2, 0.5, 4)
        c = a.cross(b)
        self.assertAlmostEqual(c * a, 0)
        self.assertAlmostEqual(c * b, 0)

    def test_magnitude_and_normalize(self):
        v = Vector3(2, 3, 6)
        self.assertEqual(abs(v), 7)
        self.assertTrue(math.isclose(abs(v.normalize()), 1))
        with self.assertRaises(ValueError):
            Vector3().normalize()

    def test_not_equal_to_other_types(self):
        self.assertNotEqual(Vector3(1, 2, 3), (1, 2, 3))


if __name__ == "__main__":
    unittest.main()

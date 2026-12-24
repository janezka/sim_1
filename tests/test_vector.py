import unittest

from sim import Vector


class TestVectorBasics(unittest.TestCase):
    def setUp(self):
        self.a = Vector(3, 4)
        self.b = Vector(1, 2)

    def test_repr(self):
        self.assertEqual(repr(self.a), "Vector(3, 4)")

    def test_str(self):
        self.assertEqual(str(Vector(3, 4)), "3i + 4j")
        self.assertEqual(str(Vector(3, -4)), "3i - 4j")
        self.assertEqual(str(Vector(-3, 0)), "-3i + 0j")


class TestVectorArithmetic(unittest.TestCase):
    def setUp(self):
        self.a = Vector(3, 4)
        self.b = Vector(1, 2)

    def test_add(self):
        self.assertEqual(self.a + self.b, Vector(4, 6))

    def test_sub(self):
        self.assertEqual(self.a - self.b, Vector(2, 2))

    def test_mul_scalar(self):
        self.assertEqual(self.a * 2, Vector(6, 8))

    def test_rmul_scalar(self):
        self.assertEqual(2 * self.a, Vector(6, 8))

    def test_div_scalar(self):
        self.assertEqual(self.a / 2, Vector(1.5, 2))

    def test_neg(self):
        self.assertEqual(-self.a, Vector(-3, -4))

    def test_mul_vector_is_dot_product(self):
        self.assertEqual(self.a * self.b, 11)
        self.assertEqual(self.b * self.a, 11)


class TestVectorMethods(unittest.TestCase):
    def setUp(self):
        self.a = Vector(3, 4)
        self.b = Vector(1, 2)

    def test_abs(self):
        self.assertEqual(abs(self.a), 5)

    def test_magnitude(self):
        self.assertEqual(self.a.magnitude(), 5)

    def test_normalize(self):
        self.assertEqual(self.a.normalize(), Vector(0.6, 0.8))

    def test_normalize_zero_vector_raises(self):
        with self.assertRaises(ValueError):
            Vector(0, 0).normalize()

    def test_dot(self):
        self.assertEqual(self.a.dot(self.b), 11)


class TestVectorSequence(unittest.TestCase):
    def setUp(self):
        self.a = Vector(3, 4)

    def test_index(self):
        self.assertEqual(self.a[0], 3)
        self.assertEqual(self.a[1], 4)
        self.assertEqual(self.a[-1], 4)

    def test_slice(self):
        self.assertEqual(self.a[:], (3, 4))

    def test_index_out_of_range_raises(self):
        with self.assertRaises(IndexError):
            self.a[2]

    def test_len(self):
        self.assertEqual(len(self.a), 2)

    def test_list_and_unpack(self):
        self.assertEqual(list(self.a), [3, 4])
        x, y = self.a
        self.assertEqual((x, y), (3, 4))

    def test_item_assignment_not_supported(self):
        with self.assertRaises(TypeError):
            self.a[0] = 7


class TestVectorEquality(unittest.TestCase):
    def test_close_floats_are_equal(self):
        self.assertEqual(Vector(0.1 + 0.2, 0), Vector(0.3, 0))

    def test_different_vectors_are_not_equal(self):
        self.assertNotEqual(Vector(3, 4), Vector(4, 3))

    def test_not_equal_to_non_vector(self):
        self.assertNotEqual(Vector(3, 4), (3, 4))


if __name__ == "__main__":
    unittest.main()

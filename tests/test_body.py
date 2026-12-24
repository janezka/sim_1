import unittest

from sim import Body, Vector


class TestBody(unittest.TestCase):
    def test_default_velocity_is_zero(self):
        self.assertEqual(Body(Vector(1, 2)).velocity, Vector(0, 0))

    def test_mass_must_be_positive(self):
        with self.assertRaises(ValueError):
            Body(Vector(0, 0), mass=0)
        with self.assertRaises(ValueError):
            Body(Vector(0, 0), mass=-1)

    def test_momentum(self):
        b = Body(Vector(0, 0), mass=2, velocity=Vector(1, 3))
        self.assertEqual(b.momentum(), Vector(2, 6))

    def test_kinetic_energy(self):
        b = Body(Vector(0, 0), mass=2, velocity=Vector(1, 0))
        self.assertEqual(b.kinetic_energy(), 1)

    def test_move(self):
        b = Body(Vector(0, 0), velocity=Vector(2, -1))
        b.move(0.5)
        self.assertEqual(b.position, Vector(1, -0.5))


if __name__ == "__main__":
    unittest.main()

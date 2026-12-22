import math
import unittest

from box2d import G, STANDARD_GRAVITY, Body, Box2d
from vectors import Vector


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


class TestBox2dCollection(unittest.TestCase):
    def test_new_box_is_empty(self):
        box = Box2d()
        self.assertEqual(len(box), 0)
        self.assertEqual(box.time, 0)

    def test_add_returns_body(self):
        box = Box2d()
        body = Body(Vector(0, 0))
        self.assertIs(box.add(body), body)
        self.assertEqual(len(box), 1)

    def test_remove(self):
        box = Box2d()
        body = box.add(Body(Vector(0, 0)))
        box.remove(body)
        self.assertEqual(len(box), 0)

    def test_iterates_bodies_in_order(self):
        p, q = Body(Vector(0, 0)), Body(Vector(1, 0))
        self.assertEqual(list(Box2d([p, q])), [p, q])

    def test_center_of_mass_of_empty_box_raises(self):
        with self.assertRaises(ValueError):
            Box2d().center_of_mass()


class TestBox2dWithoutGravity(unittest.TestCase):
    """With G=0 and no field, bodies move in straight lines."""

    def setUp(self):
        self.box = Box2d(G=0)
        self.p = self.box.add(Body(Vector(0, 0), mass=2, velocity=Vector(1, 0)))
        self.q = self.box.add(Body(Vector(10, 0), mass=1, velocity=Vector(-1, 1)))

    def test_step_moves_bodies_and_advances_time(self):
        for _ in range(3):
            self.box.step(0.5)
        self.assertEqual(self.box.time, 1.5)
        self.assertEqual(self.p.position, Vector(1.5, 0))
        self.assertEqual(self.q.position, Vector(8.5, 1.5))

    def test_default_step_is_one_second(self):
        self.box.step()
        self.assertEqual(self.box.time, 1)
        self.assertEqual(self.p.position, Vector(1, 0))

    def test_total_mass(self):
        self.assertEqual(self.box.total_mass(), 3)

    def test_total_momentum(self):
        self.assertEqual(self.box.total_momentum(), Vector(1, 1))

    def test_center_of_mass(self):
        self.assertEqual(self.box.center_of_mass(), Vector(10 / 3, 0))

    def test_no_acceleration(self):
        self.assertEqual(self.box.accelerations(), [Vector(0, 0), Vector(0, 0)])


class TestUniformField(unittest.TestCase):
    def test_dropped_ball(self):
        earth = Box2d(G=0, field=Vector(0, -STANDARD_GRAVITY))
        ball = earth.add(Body(Vector(0, 100), mass=0.5))
        for _ in range(1000):
            earth.step(0.001)
        self.assertEqual(ball.velocity, Vector(0, -STANDARD_GRAVITY))
        self.assertAlmostEqual(ball.position.y, 100 - STANDARD_GRAVITY / 2,
                               delta=0.01)

    def test_potential_energy_is_m_g_h(self):
        earth = Box2d(G=0, field=Vector(0, -STANDARD_GRAVITY))
        earth.add(Body(Vector(0, 10), mass=2))
        self.assertAlmostEqual(earth.potential_energy(),
                               2 * STANDARD_GRAVITY * 10)


class TestMutualGravity(unittest.TestCase):
    def test_two_masses_attract_equally_and_oppositely(self):
        pair = Box2d()
        a = pair.add(Body(Vector(-1, 0), mass=1e9))
        b = pair.add(Body(Vector(1, 0), mass=1e9))
        pair.step()
        self.assertGreater(a.velocity.x, 0)
        self.assertLess(b.velocity.x, 0)
        self.assertEqual(a.velocity, -b.velocity)

    def test_acceleration_follows_inverse_square_law(self):
        pair = Box2d()
        pair.add(Body(Vector(0, 0), mass=1))
        pair.add(Body(Vector(2, 0), mass=1e9))
        acc = pair.accelerations()[0]
        self.assertAlmostEqual(acc.x, G * 1e9 / 2 ** 2)
        self.assertEqual(acc.y, 0)

    def test_potential_energy_of_pair(self):
        pair = Box2d()
        pair.add(Body(Vector(0, 0), mass=3))
        pair.add(Body(Vector(0, 2), mass=4))
        self.assertAlmostEqual(pair.potential_energy(), -G * 3 * 4 / 2)

    def test_bodies_at_same_spot_do_not_crash(self):
        box = Box2d()
        box.add(Body(Vector(1, 1)))
        box.add(Body(Vector(1, 1)))
        self.assertEqual(box.accelerations(), [Vector(0, 0), Vector(0, 0)])
        box.step()

    def test_circular_orbit(self):
        M, r = 1e12, 10.0                        # kg, m  (G*M = 66.74 m³/s²)
        v = math.sqrt(G * M / r)                 # circular orbit speed, m/s
        period = 2 * math.pi * r / v             # s
        orbit = Box2d()
        star = orbit.add(Body(Vector(0, 0), mass=M))
        sat = orbit.add(Body(Vector(r, 0), mass=1, velocity=Vector(0, v)))
        e0 = orbit.total_energy()
        p0 = orbit.total_momentum()

        steps = 10000
        for _ in range(steps):
            orbit.step(period / steps)

        dist = abs(sat.position - star.position)
        drift = abs((orbit.total_energy() - e0) / e0)
        self.assertLess(abs(dist - r), 0.01 * r)                  # on its circle
        self.assertLess(abs(sat.position - Vector(r, 0)), 0.05 * r)  # back at start
        self.assertLess(drift, 1e-3)                              # energy conserved
        self.assertLess(abs(orbit.total_momentum() - p0), 1e-9)   # momentum conserved


if __name__ == "__main__":
    unittest.main()

import math
import tempfile
import unittest

from sim import G, STANDARD_GRAVITY, Body, Box2d, Vector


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


class TestTrajectoryRecording(unittest.TestCase):
    def setUp(self):
        self.box = Box2d(G=0)
        self.p = self.box.add(Body(Vector(0, 0), velocity=Vector(1, 0)))
        self.q = self.box.add(Body(Vector(5, 5), velocity=Vector(0, -1)))

    def times(self, body):
        return [pt.time for pt in body.trajectory.points]

    def positions(self, body):
        return [Vector(pt.x, pt.y) for pt in body.trajectory.points]

    def test_new_body_has_empty_trajectory(self):
        self.assertEqual(Body(Vector(0, 0)).trajectory.points, [])

    def test_add_records_start_point(self):
        self.assertEqual(self.times(self.p), [0])
        self.assertEqual(self.positions(self.p), [Vector(0, 0)])

    def test_bodies_given_to_constructor_are_recorded(self):
        body = Body(Vector(1, 2))
        Box2d([body])
        self.assertEqual(self.positions(body), [Vector(1, 2)])

    def test_every_step_records_every_body(self):
        for _ in range(3):
            self.box.step(0.5)
        self.assertEqual(self.times(self.p), [0, 0.5, 1.0, 1.5])
        self.assertEqual(self.times(self.q), [0, 0.5, 1.0, 1.5])
        self.assertEqual(self.positions(self.p),
                         [Vector(0, 0), Vector(0.5, 0), Vector(1, 0), Vector(1.5, 0)])
        self.assertEqual(self.positions(self.q),
                         [Vector(5, 5), Vector(5, 4.5), Vector(5, 4), Vector(5, 3.5)])

    def test_body_added_later_starts_at_current_time(self):
        self.box.step()
        late = self.box.add(Body(Vector(9, 9)))
        self.box.step()
        self.assertEqual(self.times(late), [1, 2])

    def test_recorded_positions_are_copies(self):
        self.p.position.x = 100          # change the live position in place
        self.assertEqual(self.positions(self.p), [Vector(0, 0)])

    def test_each_body_has_its_own_trajectory(self):
        self.assertNotEqual(self.p.trajectory.id, self.q.trajectory.id)

    def test_removed_body_stops_recording(self):
        self.box.remove(self.q)
        self.box.step()
        self.assertEqual(len(self.q.trajectory.points), 1)
        self.assertEqual(len(self.p.trajectory.points), 2)

    def test_save_trajectories_writes_one_file_per_body(self):
        self.box.step()
        with tempfile.TemporaryDirectory() as tmp:
            paths = self.box.save_trajectories(tmp)
            self.assertEqual(
                [p.name for p in paths],
                [f"trajectory_{self.p.trajectory.id}.txt",
                 f"trajectory_{self.q.trajectory.id}.txt"])
            pid = self.p.trajectory.id
            self.assertEqual(paths[0].read_text(encoding="utf-8").splitlines(),
                             [f"0 0 _ 0.0 {pid} 0",
                              f"1.0 0.0 _ 1.0 {pid} 0"])

    def test_record_false_records_nothing(self):
        box = Box2d(G=0, record=False)
        body = box.add(Body(Vector(0, 0), velocity=Vector(1, 0)))
        box.step()
        self.assertEqual(body.trajectory.points, [])

    def test_record_every_nth_step(self):
        box = Box2d(G=0, record_every=3)
        body = box.add(Body(Vector(0, 0), velocity=Vector(1, 0)))
        for _ in range(10):
            box.step()
        self.assertEqual(self.times(body), [0, 3, 6, 9])
        self.assertEqual(self.positions(body),
                         [Vector(0, 0), Vector(3, 0), Vector(6, 0), Vector(9, 0)])
        self.assertEqual(box.step_count, 10)

    def test_record_every_counts_steps_not_time(self):
        box = Box2d(G=0, record_every=2)
        body = box.add(Body(Vector(0, 0)))
        for _ in range(4):
            box.step(0.5)
        self.assertEqual(self.times(body), [0, 1.0, 2.0])

    def test_record_every_default_is_every_step(self):
        box = Box2d(G=0)
        self.assertEqual(box.record_every, 1)

    def test_record_every_must_be_positive_whole_number(self):
        for bad in (0, -1, 2.5, True, "3"):
            with self.assertRaises(ValueError):
                Box2d(record_every=bad)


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

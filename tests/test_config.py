import tempfile
import unittest
from pathlib import Path

from sim import DATASET_FOLDER, G, Box2d, ConfigError, Vector, load_config

ROOT = Path(__file__).resolve().parent.parent

FULL = """
[simulation]
G = 1.5
steps = 20
dt = 0.5

[output]
record = false
record_every = 50
folder = "out"

[[bodies]]
position = [3, 4]
mass = 10
velocity = [-1, 0.5]

[[bodies]]
position = [-3.0, -4.0]
"""


class ConfigTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "cfg.toml"

    def tearDown(self):
        self.tmp.cleanup()

    def load(self, text):
        self.path.write_text(text, encoding="utf-8")
        return load_config(self.path)

    def assertConfigError(self, text, *fragments):
        with self.assertRaises(ConfigError) as cm:
            self.load(text)
        for fragment in fragments:
            self.assertIn(fragment, str(cm.exception))


class TestLoadValid(ConfigTestCase):
    def test_reads_all_values(self):
        cfg = self.load(FULL)
        self.assertEqual((cfg.G, cfg.steps, cfg.dt), (1.5, 20, 0.5))
        self.assertEqual((cfg.record, cfg.record_every, cfg.folder), (False, 50, "out"))
        self.assertEqual(len(cfg.bodies), 2)
        b = cfg.bodies[0]
        self.assertEqual((b.position, b.mass, b.velocity),
                         (Vector(3, 4), 10, Vector(-1, 0.5)))

    def test_defaults(self):
        cfg = self.load("[[bodies]]\nposition = [1, 2]\n")
        self.assertEqual(cfg.G, G)
        self.assertEqual((cfg.steps, cfg.dt), (1000, 1.0))
        self.assertEqual((cfg.record, cfg.record_every, cfg.folder),
                         (True, 1, DATASET_FOLDER))
        b = cfg.bodies[0]
        self.assertEqual((b.mass, b.velocity), (1.0, Vector(0, 0)))

    def test_make_box(self):
        cfg = self.load(FULL)
        box = cfg.make_box()
        self.assertIsInstance(box, Box2d)
        self.assertEqual((box.G, box.record, box.record_every, len(box)),
                         (1.5, False, 50, 2))
        b = box.bodies[0]
        self.assertEqual((b.position, b.mass, b.velocity),
                         (Vector(3, 4), 10, Vector(-1, 0.5)))

    def test_make_box_gives_fresh_bodies(self):
        cfg = self.load(FULL)
        first, second = cfg.make_box(), cfg.make_box()
        first.step()
        self.assertIsNot(first.bodies[0], second.bodies[0])
        self.assertEqual(second.bodies[0].position, Vector(3, 4))
        self.assertEqual(cfg.bodies[0].position, Vector(3, 4))

    def test_project_config_file_loads(self):
        # Only checks that the shipped file is valid: its values are free to change.
        cfg = load_config(ROOT / "sim_config.toml")
        self.assertGreaterEqual(len(cfg.bodies), 1)
        self.assertEqual(len(cfg.make_box()), len(cfg.bodies))


class TestLoadErrors(ConfigTestCase):
    def test_missing_file(self):
        with self.assertRaises(ConfigError) as cm:
            load_config(Path(self.tmp.name) / "nope.toml")
        self.assertIn("not found", str(cm.exception))

    def test_invalid_toml(self):
        self.assertConfigError("[simulation\n", "invalid TOML")

    def test_no_bodies(self):
        self.assertConfigError("[simulation]\nsteps = 1\n", "[[bodies]]")

    def test_body_needs_position(self):
        self.assertConfigError("[[bodies]]\nmass = 1\n", "body 1", "position")

    def test_bad_vector(self):
        self.assertConfigError("[[bodies]]\nposition = [1]\n", "[x, y]")
        self.assertConfigError("[[bodies]]\nposition = [1, 'a']\n", "number")

    def test_mass_must_be_positive(self):
        self.assertConfigError("[[bodies]]\nposition = [0, 0]\nmass = 0\n", "mass", "> 0")

    def test_unknown_keys_reported(self):
        body = "[[bodies]]\nposition = [0, 0]\n"
        self.assertConfigError(body + "[simulation]\nstep = 5\n", "unknown", "step")
        self.assertConfigError("[[bodies]]\nposition = [0, 0]\nvelocty = [0, 0]\n",
                               "unknown", "velocty")
        self.assertConfigError(body + "[extra]\na = 1\n", "unknown", "extra")

    def test_bad_steps_and_dt(self):
        body = "[[bodies]]\nposition = [0, 0]\n"
        self.assertConfigError(body + "[simulation]\nsteps = -1\n", "steps")
        self.assertConfigError(body + "[simulation]\nsteps = 2.5\n", "steps")
        self.assertConfigError(body + "[simulation]\ndt = 0\n", "dt")

    def test_bad_output(self):
        body = "[[bodies]]\nposition = [0, 0]\n"
        self.assertConfigError(body + "[output]\nrecord = 1\n", "record")
        self.assertConfigError(body + "[output]\nfolder = ''\n", "folder")
        self.assertConfigError(body + "[output]\nrecord_every = 0\n", "record_every")
        self.assertConfigError(body + "[output]\nrecord_every = 1.5\n", "record_every")


if __name__ == "__main__":
    unittest.main()

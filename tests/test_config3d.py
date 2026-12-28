import tempfile
import unittest
from pathlib import Path

from sim import G
from sim.config import ConfigError
from sim3d import DATASET_FOLDER, Box3d, Vector3, load_config

ROOT = Path(__file__).resolve().parent.parent

FULL = """
[simulation]
name = "test run"
G = 1.5
steps = 20
dt = 0.5

[output]
record = false
record_every = 50
folder = "out3d"

[[bodies]]
position = [3, 4, 5]
mass = 10
velocity = [-1, 0.5, 2]

[[bodies]]
position = [-3.0, -4.0, -5.0]
"""


class Config3dTestCase(unittest.TestCase):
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


class TestLoadValid(Config3dTestCase):
    def test_reads_all_values(self):
        cfg = self.load(FULL)
        self.assertEqual((cfg.G, cfg.steps, cfg.dt), (1.5, 20, 0.5))
        self.assertEqual((cfg.record, cfg.record_every, cfg.folder),
                         (False, 50, "out3d"))
        b = cfg.bodies[0]
        self.assertEqual((b.position, b.mass, b.velocity),
                         (Vector3(3, 4, 5), 10, Vector3(-1, 0.5, 2)))

    def test_defaults(self):
        cfg = self.load("[[bodies]]\nposition = [1, 2, 3]\n")
        self.assertEqual((cfg.G, cfg.steps, cfg.dt), (G, 1000, 1.0))
        self.assertEqual((cfg.record, cfg.record_every, cfg.folder),
                         (True, 1, DATASET_FOLDER))
        b = cfg.bodies[0]
        self.assertEqual((b.mass, b.velocity), (1.0, Vector3(0, 0, 0)))

    def test_make_box(self):
        box = self.load(FULL).make_box()
        self.assertIsInstance(box, Box3d)
        self.assertEqual((box.G, box.record, box.record_every, len(box)),
                         (1.5, False, 50, 2))
        self.assertEqual(box.pos.tolist(), [[3, 4, 5], [-3, -4, -5]])
        self.assertEqual(box.mass.tolist(), [10, 1])
        self.assertEqual(box.vel.tolist(), [[-1, 0.5, 2], [0, 0, 0]])

    def test_project_config_file_loads(self):
        cfg = load_config(ROOT / "sim3d_config.toml")
        self.assertGreaterEqual(len(cfg.bodies), 1)
        self.assertEqual(len(cfg.make_box()), len(cfg.bodies))


class TestLoadErrors(Config3dTestCase):
    def test_missing_file(self):
        with self.assertRaises(ConfigError):
            load_config(Path(self.tmp.name) / "nope.toml")

    def test_vectors_need_three_numbers(self):
        self.assertConfigError("[[bodies]]\nposition = [1, 2]\n", "[x, y, z]")
        self.assertConfigError("[[bodies]]\nposition = [0, 0, 0]\n"
                               "velocity = [1, 2]\n", "velocity", "[x, y, z]")
        self.assertConfigError("[[bodies]]\nposition = [1, 2, 'a']\n", "number")

    def test_vo_is_not_supported_in_3d(self):
        self.assertConfigError("[[bodies]]\nposition = [0, 0, 0]\nvo = 1\n",
                               "unknown", "vo")

    def test_no_bodies(self):
        self.assertConfigError("[simulation]\nsteps = 1\n", "[[bodies]]")

    def test_bad_values(self):
        body = "[[bodies]]\nposition = [0, 0, 0]\n"
        self.assertConfigError(body + "mass = 0\n", "mass", "> 0")
        self.assertConfigError(body + "[simulation]\ndt = 0\n", "dt")
        self.assertConfigError(body + "[output]\nrecord_every = 0\n", "record_every")
        self.assertConfigError(body + "[simulation]\nstep = 5\n", "unknown", "step")


if __name__ == "__main__":
    unittest.main()

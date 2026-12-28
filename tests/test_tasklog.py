import re
import tempfile
import unittest
from pathlib import Path

from sim.tasklog import log_end, log_start

STAMP = r"\d{4}-\d\d-\d\d \d\d:\d\d:\d\d"


class TestTaskLog(unittest.TestCase):
    def test_start_and_end_lines_are_appended(self):
        with tempfile.TemporaryDirectory() as tmp:
            log = Path(tmp) / "sim.log"
            log.write_text("earlier line\n", encoding="utf-8")
            log_start("cfg.toml", "out", log_file=log)
            log_end("cfg.toml", log_file=log)
            lines = log.read_text(encoding="utf-8").splitlines()
        self.assertEqual(lines[0], "earlier line")
        self.assertRegex(lines[1], rf"^{STAMP} start config=cfg\.toml folder=out$")
        self.assertRegex(lines[2], rf"^{STAMP} end config=cfg\.toml$")
        self.assertEqual(len(lines), 3)


if __name__ == "__main__":
    unittest.main()

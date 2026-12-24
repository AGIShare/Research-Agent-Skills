import json
import subprocess
import sys
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
from scripts.run import evaluate

HERE = Path(__file__).resolve().parent


class Checks(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((HERE / "example.json").read_text(encoding="utf-8"))

    def test_example(self):
        output = subprocess.check_output(
            [sys.executable, HERE / "scripts" / "run.py", HERE / "example.json"])
        self.assertEqual(json.loads(output), json.loads((HERE / "expected.json").read_text(encoding="utf-8")))

    def test_missing_input(self):
        with self.assertRaises(ValueError):
            evaluate({})

    def test_repeated_cohorts_and_threshold(self):
        self.data["minimum"] = 3
        out = evaluate(self.data)
        self.assertEqual([r["count"] for r in out["cells"]], [0, 1, 1, 2])
        self.assertEqual(out["cells"][-1]["status"], "sparse")

    def test_excluded_observation(self):
        self.data["exclude"] = [self.data["observations"][0]]
        with self.assertRaises(ValueError):
            evaluate(self.data)

    def test_invalid_threshold(self):
        self.data["minimum"] = True
        with self.assertRaises(ValueError):
            evaluate(self.data)


if __name__ == "__main__":
    unittest.main()

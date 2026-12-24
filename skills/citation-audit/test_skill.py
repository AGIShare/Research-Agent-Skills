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

    def test_locations_and_suffixes(self):
        self.data["citations"].append({"at": "p.5", "key": "陈 2021"})
        out = evaluate(self.data)
        self.assertEqual(out["uncited"], ["L2"])
        self.assertEqual(len(out["ambiguous"]), 2)
        self.assertEqual(out["matched"][0]["candidates"], ["L1"])

    def test_duplicate_id(self):
        self.data["references"].append(self.data["references"][0])
        with self.assertRaises(ValueError):
            evaluate(self.data)


if __name__ == "__main__":
    unittest.main()

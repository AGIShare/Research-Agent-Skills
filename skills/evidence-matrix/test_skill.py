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

    def test_bad_location_and_mismatch(self):
        self.data["evidence"][0]["at"] = "p. 8"
        out = evaluate(self.data)
        self.assertEqual([r["reason"] for r in out["flagged"]], ["missing_locator", "quote_mismatch"])
        self.assertEqual(out["matrix"][0]["source_count"], 1)
        self.assertFalse(out["matrix"][0]["mixed_stances"])

    def test_no_double_count(self):
        row = self.data["evidence"][0]
        self.data["evidence"].append({**row, "quote": "试点后"})
        self.assertEqual(evaluate(self.data)["matrix"][0]["source_count"], 2)


if __name__ == "__main__":
    unittest.main()

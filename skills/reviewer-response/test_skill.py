import json
import subprocess
import sys
import unittest
from pathlib import Path
from runpy import run_path

ROOT = Path(__file__).resolve().parent
CLI = ROOT / "scripts" / "run.py"
audit = run_path(str(CLI))["audit"]


class Checks(unittest.TestCase):
    def test_cli_example(self):
        raw = subprocess.check_output([sys.executable, str(CLI), str(ROOT / "example.json")])
        self.assertEqual(json.loads(raw), json.loads((ROOT / "expected.json").read_text(encoding="utf-8")))

    def test_bad_input(self):
        with self.assertRaises(ValueError):
            audit({})

    def test_duplicates(self):
        item = {"id": "R1", "text": "Issue"}
        with self.assertRaises(ValueError):
            audit({"comments": [item, item]})

    def test_location_required(self):
        payload = json.loads((ROOT / "example.json").read_text(encoding="utf-8"))
        payload["replies"][0]["evidence"][0]["quote"] = "The district is the unit."
        payload["replies"].append({"id": "R3.1"})
        out = audit(payload)
        self.assertEqual(out["orphan_replies"], ["R3.1"])
        self.assertEqual(out["ledger"][0]["issues"], ["evidence_1_quote_not_found", "need_revision_location"])

    def test_spacing_and_ambiguity(self):
        payload = json.loads((ROOT / "example.json").read_text(encoding="utf-8"))
        payload["sources"]["revision:p4 L12"] = "Our unit\nis the firm-year."
        self.assertEqual(audit(payload)["ledger"][0]["issues"], [])
        payload["sources"]["revision:p4 L12"] *= 2
        self.assertIn("evidence_1_ambiguous_quote", audit(payload)["ledger"][0]["issues"])


if __name__ == "__main__":
    unittest.main()

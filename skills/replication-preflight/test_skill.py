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

    def test_comments_and_continuations(self):
        script = ('version 17\n/* do bad\n*/\n* ssc install bad\n'
                  'use ///\n "data/中文 file", clear // comment\nset seed 42\n'
                  'gen u=runiform()\nesttab')
        out = audit({"entry": "s.do", "scripts": {"s.do": script},
                     "files": ["data/中文 file.dta"], "packages": {"estout": "3.32"}})
        self.assertEqual(out["findings"], [])

    def test_missing_external_dynamic(self):
        script = 'do setup\nuse "https://example.org/demo.dta"\nuse "$root/demo.dta"\nuse "../private"'
        rows = audit({"entry": "s.do", "scripts": {"s.do": script}})["findings"]
        self.assertEqual([r["code"] for r in rows], ["script_not_listed", "external_source",
                         "resolve_input_manually", "outside_bundle", "check_stata_version"])
        self.assertEqual(rows[0]["detail"], "setup.do")

    def test_bad_path(self):
        with self.assertRaises(ValueError):
            audit({"entry": "../a.do", "scripts": {"../a.do": "version 17"}})


if __name__ == "__main__":
    unittest.main()

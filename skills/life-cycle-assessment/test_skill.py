import json
import unittest
from pathlib import Path

from scripts.run import analyze, unique


class TestStudy(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(Path(__file__).with_name("example.json").read_text(encoding="utf8"))

    def test_inventory_and_intensity(self):
        r = analyze(self.data)
        b = r["baseline"]
        self.assertEqual(r["coverage"], "all_five_stages_listed")
        self.assertEqual(b["climate"]["inventory_total"], 900)
        self.assertEqual(b["climate"]["largest_stages"], ["materials"])
        self.assertAlmostEqual(b["climate"]["per_functional_unit"], .03)
        self.assertAlmostEqual(b["acidification"]["inventory_total"], 3.6)
        for impact in b.values():
            self.assertAlmostEqual(sum(impact["stage_percent"].values()), 100)
            for field in ("activity_per_unit", "stage_per_unit"):
                self.assertAlmostEqual(sum(impact[field].values()), impact["per_functional_unit"])

    def test_scenarios_are_independent(self):
        r = analyze(self.data)["scenarios"]
        self.assertEqual(r["cleaner_power"]["results"]["climate"]["per_functional_unit"], .025)
        self.assertEqual(r["cleaner_power"]["results"]["acidification"]["change_percent"], 0)
        self.assertEqual(r["lower_yield"]["results"]["climate"]["change_percent"], 25)

    def test_allocation_and_amount(self):
        self.data["inventory"][0]["allocation"] = .5
        self.data["scenarios"][0]["changes"] = {"equipment": {"amount": 100}}
        r = analyze(self.data)
        self.assertEqual(r["baseline"]["climate"]["inventory_total"], 700)
        case = r["scenarios"]["cleaner_power"]["results"]
        self.assertEqual(case["climate"]["per_functional_unit"], .02)

    def test_missing_stage_and_exclusion(self):
        self.data["inventory"].pop()
        with self.assertRaisesRegex(ValueError, "Missing stages"):
            analyze(self.data)
        self.data["excluded_stages"] = {"end_of_life": "Study excludes dismantling"}
        r = analyze(self.data)
        self.assertEqual(r["coverage"], "partial")
        self.assertNotIn("end_of_life", r["baseline"]["climate"]["stage_per_unit"])

    def test_gate(self):
        self.data.update(boundary="cradle-to-gate", functional_units=1,
                         functional_unit="1 system at gate", scenarios=[])
        with self.assertRaises(ValueError):
            analyze(self.data)
        self.data["inventory"] = self.data["inventory"][:2]
        r = analyze(self.data)
        self.assertEqual(r["coverage"], "partial")
        self.assertEqual(r["baseline"]["climate"]["per_functional_unit"], 700)

    def test_invalid_rows(self):
        row = self.data["inventory"][0]
        for key, value in [("unit", "t"), ("allocation", 1.5), ("allocation", 0),
                           ("factor_source", " "), ("amount", True), ("amount", -1),
                           ("amount", float("nan")), ("id", "factory_power"),
                           ("factors", {"climate": 1})]:
            with self.subTest(k=key, v=value), self.assertRaises(ValueError):
                old = row[key]
                row[key] = value
                analyze(self.data)
            row[key] = old

    def test_zero_baseline(self):
        for row in self.data["inventory"]:
            row["factors"]["climate"] = 0
        r = analyze(self.data)
        self.assertIsNone(r["baseline"]["climate"]["stage_percent"]["materials"])
        self.assertEqual(r["baseline"]["climate"]["largest_stages"], [])
        self.assertIsNone(r["scenarios"]["cleaner_power"]["results"]["climate"]["change_percent"])

    def test_invalid_scenarios(self):
        for changes in ({"missing": {"amount": 1}}, {"equipment": {"factors": {"foo": 2}}},
                        {"equipment": {"amount": -1}}):
            self.data["scenarios"][0]["changes"] = changes
            with self.assertRaises(ValueError):
                analyze(self.data)

    def test_zero_output(self):
        self.data["functional_units"] = 0
        with self.assertRaises(ValueError):
            analyze(self.data)

    def test_unsupported_offsets_cannot_be_silently_ignored(self):
        self.data["offsets"] = 100
        with self.assertRaises(ValueError):
            analyze(self.data)

    def test_repeated_keys(self):
        with self.assertRaises(ValueError):
            json.loads('{"amount":1, "amount":2}', object_pairs_hook=unique)


if __name__ == "__main__":
    unittest.main()

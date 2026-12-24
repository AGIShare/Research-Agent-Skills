import json
from pathlib import Path
from scripts.run import analyze

base = Path(__file__).parent
sample = json.loads((base / "example.json").read_text(encoding="utf8"))
actual = analyze(sample)
assert actual == json.loads((base / "expected.json").read_text(encoding="utf8"))
assert set(actual["checks"][0]["differences"]) == {"stars", "n"}
sample["estimates"][0]["p"] = 0.01
assert analyze(sample)["checks"][0]["differences"]["stars"]["expected"] == "**"
sample["reported"][0]["term"] = "other"
assert len(analyze(sample)["checks"]) == 2

sample = json.loads((base / "example.json").read_text(encoding="utf8"))
sample["estimates"][0]["p"] = False
try:
    analyze(sample)
    raise AssertionError("Invalid input was accepted")
except ValueError:
    pass

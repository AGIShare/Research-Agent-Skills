import json
from pathlib import Path
from scripts.run import analyze

base = Path(__file__).parent
sample = json.loads((base / "example.json").read_text(encoding="utf8"))
actual = analyze(sample)
assert actual == json.loads((base / "expected.json").read_text(encoding="utf8"))
assert actual["combustion_tCO2"] == 220
assert abs(sum(v["share"] for v in actual["fuels"].values()) - 1) < 1e-10
sample["fuels"][0]["TJ"] = -1
try:
    analyze(sample)
    raise AssertionError("negative energy")
except ValueError:
    pass

import json
from pathlib import Path
from scripts.run import analyze

base = Path(__file__).parent
sample = json.loads((base / "example.json").read_text(encoding="utf8"))
actual = analyze(sample)
assert actual == json.loads((base / "expected.json").read_text(encoding="utf8"))
assert actual["change_tCO2"] == -250
assert abs(sum(actual["effects_tCO2"].values())+250) < 1e-6
sample["periods"][1]["tCO2"] = 2000
assert analyze(sample)["unrounded_residual_tCO2"] == 0
sample["periods"][1]["energy_TJ"] = 0
try:
    analyze(sample)
    raise AssertionError("zero energy")
except ValueError:
    pass

sample = json.loads((base / "example.json").read_text(encoding="utf8"))
sample["periods"][0]["year"] = 2020.5
try:
    analyze(sample)
    raise AssertionError("Invalid input was accepted")
except ValueError:
    pass

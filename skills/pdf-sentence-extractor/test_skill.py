import json
from pathlib import Path
from scripts.run import analyze

base = Path(__file__).parent
sample = json.loads((base / "example.json").read_text(encoding="utf8"))
actual = analyze(sample)
assert actual == json.loads((base / "expected.json").read_text(encoding="utf8"))
assert actual["candidates"][1]["text"] == "政策实施后，平均成本下降了 2.5%。"
assert actual["blank_or_scan"] == [3]
assert analyze({"pages": ["rose by", "five units."]})["candidates"][0]["display_text"] == "rose by five units."
assert len(analyze({"pages": ["abc", "", "def."]})["candidates"]) == 2
assert len(analyze({"pages": ["Test 3.5. Another."]})["candidates"]) == 2

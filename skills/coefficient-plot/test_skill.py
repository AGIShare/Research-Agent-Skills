import json
from pathlib import Path
from scripts.run import analyze

base = Path(__file__).parent
sample = json.loads((base / "example.json").read_text(encoding="utf8"))
actual = analyze(sample)
assert actual == json.loads((base / "expected.json").read_text(encoding="utf8"))
from xml.etree import ElementTree as ET
assert len(ET.fromstring(actual["svg"]).findall(".//{*}circle")) == 2
sample["rows"][0]["label"] = "<A&B>"
assert "&lt;A&amp;B&gt;" in analyze(sample)["svg"]

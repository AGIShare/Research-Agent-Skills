"""Run all ten examples and regression tests. No network or optional packages."""
import json
import subprocess
import sys
from pathlib import Path

skills = sorted(p for p in (Path(__file__).parent / "skills").iterdir() if p.is_dir())
if len(skills) != 10:
    sys.exit("Expected the ten v0.1 skills")

for folder in skills:
    cmd = [sys.executable, "-B", "-X", "utf8"]
    result = subprocess.check_output(cmd + ["scripts/run.py", "example.json"], cwd=folder)
    expected = json.loads((folder / "expected.json").read_text(encoding="utf8"))
    if json.loads(result) != expected:
        sys.exit(f"Example mismatch in {folder.name}")
    subprocess.run(cmd + ["test_skill.py"], cwd=folder, check=True)
    print(f"OK  {folder.name}")

"""Offline helper for energy-carbon-inventory."""
import json
import sys
from pathlib import Path
import math


def analyze(data):
    if not data["boundary"].strip() or not data["fuels"]:
        raise ValueError("Specify boundary and fuels")
    rows = {}
    for row in data["fuels"]:
        fuel = row["fuel"].strip()
        if not fuel or fuel in rows or not row["source"].strip():
            raise ValueError("Duplicate fuel or missing label/source")
        energy, factor = row["TJ"], row["kgCO2_per_TJ"]
        for value in (energy, factor):
            if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
                raise ValueError("Invalid amount or factor")
        rows[fuel] = {**row, "tCO2": energy * factor / 1000}
    total = math.fsum(row["tCO2"] for row in rows.values())
    for row in rows.values():
        row["share"] = row["tCO2"] / total if total else None
    return {"boundary": data["boundary"], "combustion_tCO2": total, "fuels": rows}


if __name__ == "__main__":
    try:
        if len(sys.argv) != 2:
            raise ValueError("Pass one JSON file")
        payload = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8-sig"))
        result = analyze(payload)
        print(json.dumps(result, allow_nan=False, indent=2))
    except (ValueError, TypeError, KeyError, OSError, IndexError, ArithmeticError) as exc:
        sys.exit(f"Invalid input: {exc}")

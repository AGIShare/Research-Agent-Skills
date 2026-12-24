"""Offline helper for carbon-lmdi."""
import json
import sys
from pathlib import Path
import math


def analyze(data):
    first, last = data["periods"]
    if any(type(row["year"]) is not int for row in (first, last)):
        raise ValueError("Years must be integers")
    if not data["scope"].strip() or int(first["year"]) >= int(last["year"]):
        raise ValueError("Specify scope and chronological years")


    def factors(row):
        y, e, c = (row[key] for key in ("real_gdp", "energy_TJ", "tCO2"))
        for v in (y, e, c):
            if type(v) not in (float, int) or not math.isfinite(v) or v <= 0:
                raise ValueError("Positive finite values required")
        return y, e/y, c/e


    a, b = factors(first), factors(last)
    c0, c1 = first["tCO2"], last["tCO2"]
    delta = c1 - c0
    weight = c0 if delta == 0 else delta / math.log1p(delta / c0)
    names = ("activity", "energy_intensity", "carbon_per_energy")
    effects = {k: weight * math.log(y/x) for k, x, y in zip(names, a, b)}
    residual = delta - math.fsum(effects.values())
    if abs(residual) > 1e-9 * max(c0, c1):
        raise ArithmeticError("Check decomposition precision")
    return {"scope": data["scope"], "years": [first["year"], last["year"]],
            "change_tCO2": delta, "effects_tCO2": {k: round(v, 8) for k, v in effects.items()},
            "unrounded_residual_tCO2": round(residual, 10)}


if __name__ == "__main__":
    try:
        if len(sys.argv) != 2:
            raise ValueError("Pass one JSON file")
        payload = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8-sig"))
        result = analyze(payload)
        print(json.dumps(result, allow_nan=False, indent=2))
    except (ValueError, TypeError, KeyError, OSError, IndexError, ArithmeticError) as exc:
        sys.exit(f"Invalid input: {exc}")

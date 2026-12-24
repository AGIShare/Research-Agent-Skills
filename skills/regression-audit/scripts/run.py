"""Offline helper for regression-audit."""
import json
import sys
from pathlib import Path
import re
import math
from decimal import Decimal, ROUND_HALF_UP


def analyze(data):
    def keyed(rows):
        result = {}
        for row in rows:
            key = (row["model"], row["term"])
            if key in result or not all(key):
                raise ValueError("Duplicate or empty model/term")
            if type(row["n"]) is not int or row["n"] <= 0:
                raise ValueError("Invalid sample size")
            result[key] = row
        return result


    pub, raw = keyed(data["reported"]), keyed(data["estimates"])
    if not data["run_id"].strip() or not pub or not raw:
        raise ValueError("Missing run or tables")
    checks = []
    for key in sorted(pub.keys() | raw.keys()):
        a, b = pub.get(key), raw.get(key)
        diff = {}
        if a is None or b is None:
            diff["missing"] = "reported" if not a else "estimates"
        else:
            if any(type(b[k]) not in (int, float) or not math.isfinite(b[k])
                   for k in ("p", "b", "se")):
                raise ValueError("Expected numeric p, b and se")
            if not 0 <= b["p"] <= 1 or b["se"] < 0:
                raise ValueError("Invalid p or se")
            expected = {"stars": "*" * sum(b["p"] < t for t in (.1, .05, .01)), "n": b["n"]}
            for k in ("b", "se"):
                if not re.fullmatch(r"-?\d+(?:\.\d+)?", a[k]):
                    raise ValueError("Use fixed-point strings")
                value = Decimal(str(b[k]))
                if not value.is_finite():
                    raise ValueError("Nonfinite estimate")
                rounded = value.quantize(Decimal(a[k]), rounding=ROUND_HALF_UP)
                if Decimal(a[k]) != rounded:
                    expected[k] = str(rounded)
            for k, v in expected.items():
                if a[k] != v:
                    diff[k] = {"reported": a[k], "expected": v}
        checks.append({"model": key[0], "term": key[1], "differences": diff})
    return {"run_id": data["run_id"], "checks": checks}


if __name__ == "__main__":
    try:
        if len(sys.argv) != 2:
            raise ValueError("Pass one JSON file")
        payload = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8-sig"))
        result = analyze(payload)
        print(json.dumps(result, allow_nan=False, indent=2))
    except (ValueError, TypeError, KeyError, OSError, IndexError, ArithmeticError) as exc:
        sys.exit(f"Invalid input: {exc}")

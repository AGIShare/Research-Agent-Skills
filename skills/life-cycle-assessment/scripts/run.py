"""Screening product LCA from activity data and pre-characterised factors."""
import argparse
import json
from decimal import Decimal, InvalidOperation, localcontext
from pathlib import Path

STAGES = ("materials", "manufacturing", "distribution", "use", "end_of_life")
BOUNDARIES = {"cradle-to-gate": STAGES[:2], "cradle-to-grave": STAGES}
CLIMATE = "climate"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def label(value):
    require(isinstance(value, str) and value.strip() == value and value, "Expected nonblank label")
    return value


def number(value, *, positive=False):
    require(type(value) in (int, float, Decimal), "Expected a number")
    x = Decimal(str(value))
    require(x.is_finite() and x >= 0 and (x or not positive), "Check amount, yield or factor")
    return x


def out(value):
    # Store only final results as JSON numbers.
    x = float(value)
    require(abs(x) < float("inf") and (x or not value), "Result outside JSON numeric range")
    return x


def analyze(data):
    with localcontext() as ctx:
        ctx.prec = 36
        return calculate(data)


def calculate(data):
    info = {k: label(data[k]) for k in ("product", "goal", "functional_unit", "boundary",
                                        "geography", "period", "allocation_rule", "cutoffs")}
    require(set(data) <= set(info) | {"functional_units", "indicators", "inventory",
                                      "excluded_stages", "scenarios"},
            "Unexpected study field. Check optional fields and unsupported credits")
    require(info["boundary"] in BOUNDARIES, "Unknown boundary")
    stages = BOUNDARIES[info["boundary"]]
    units = number(data["functional_units"], positive=True)
    cats = data["indicators"]
    require(isinstance(cats, dict) and CLIMATE in cats, "Include a climate indicator")
    for name, spec in cats.items():
        label(name)
        label(spec["unit"])
        label(spec["method"])
    require(cats[CLIMATE]["unit"] == "kg CO2e", "Climate results require kg CO2e")

    excluded = data.get("excluded_stages", {})
    require(isinstance(excluded, dict) and set(excluded) < set(stages),
            "Exclude only applicable stages and keep at least one")
    for reason in excluded.values():
        label(reason)
    rows = {}
    require(isinstance(data["inventory"], list) and data["inventory"], "Missing inventory")
    for row in data["inventory"]:
        require(set(row) == {"id", "stage", "unit", "amount", "factor_per", "allocation",
                             "activity_source", "factor_source", "factors"},
                "Check activity fields against example.json")
        key = label(row["id"])
        require(key not in rows, "Duplicate activity " + key)
        stage = row["stage"]
        require(stage in stages and stage not in excluded, "Stage outside scope: " + str(stage))
        unit = label(row["unit"])
        require(unit == row["factor_per"], "Activity and factor units disagree for " + key)
        label(row["activity_source"])
        label(row["factor_source"])
        share = number(row["allocation"], positive=True)
        require(share <= 1, "Use a fraction for allocation")
        require(isinstance(row["factors"], dict) and row["factors"].keys() == cats.keys(),
                "Provide a factor for every indicator for " + key)
        amount = number(row["amount"])
        rows[key] = (stage, amount, share, {k: number(row["factors"][k]) for k in cats})
    missing = set(stages) - set(excluded) - {r[0] for r in rows.values()}
    require(not missing, "Missing stages: " + ", ".join(sorted(missing)))

    def evaluate(count, changes):
        results = {}
        for cat in cats:
            parts = {}
            totals = {s: Decimal(0) for s in stages if s not in excluded}
            for key, (stage, amount, allocation, factors) in rows.items():
                change = changes.get(key, {})
                qty = number(change.get("amount", amount))
                factor = number(change.get("factors", {}).get(cat, factors[cat]))
                parts[key] = qty * allocation * factor
                totals[stage] += parts[key]
            total = sum(totals.values())
            results[cat] = {
                "inventory_total": out(total),
                "per_functional_unit": out(total / count),
                "stage_per_unit": {s: out(v / count) for s, v in totals.items()},
                "stage_percent": {s: out(100 * v / total) if total else None
                                  for s, v in totals.items()},
                "largest_stages": [s for s, v in totals.items() if v == max(totals.values())]
                                  if total else [],
                "activity_per_unit": {k: out(v / count) for k, v in parts.items()},
            }
        return results

    baseline = evaluate(units, {})
    scenarios = {}
    require(isinstance(data.get("scenarios", []), list), "Expected a list of scenarios")
    for case in data.get("scenarios", []):
        name = label(case["name"])
        require(name not in scenarios, "Duplicate scenario")
        require(set(case) <= {"name", "assumption", "functional_units", "changes"},
                "Unrecognised scenario option")
        count = number(case.get("functional_units", units), positive=True)
        changes = case.get("changes", {})
        require(isinstance(changes, dict) and changes.keys() <= rows.keys(), "Unknown activity")
        require(changes or count != units, "Empty scenario")
        for change in changes.values():
            require(isinstance(change, dict) and change and set(change) <= {"amount", "factors"},
                    "Only amount and factors can change")
            if "factors" in change:
                f = change["factors"]
                require(isinstance(f, dict) and f and f.keys() <= cats.keys(), "Unknown indicator")
        calculated = evaluate(count, changes)
        summary = {}
        for cat, values in calculated.items():
            old = baseline[cat]["per_functional_unit"]
            new = values["per_functional_unit"]
            summary[cat] = {"per_functional_unit": new,
                            "change_percent": round(100 * (new / old - 1), 8) if old else None}
        scenarios[name] = {"assumption": label(case["assumption"]),
                           "functional_units": out(count), "results": summary}

    return {"study": info, "functional_units": out(units), "indicators": cats,
            "excluded_stages": excluded,
            "coverage": "partial" if excluded or stages != STAGES else "all_five_stages_listed",
            "baseline": baseline, "scenarios": scenarios,
            "notice": "Screening only. Retain input sources and check omissions before reporting."}


def unique(pairs):
    obj = {}
    for key, value in pairs:
        require(key not in obj, "Duplicate JSON key " + key)
        obj[key] = value
    return obj


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inventory", type=Path)
    args = parser.parse_args()
    try:
        raw = args.inventory.read_text(encoding="utf-8-sig")
        data = json.loads(raw, object_pairs_hook=unique)
        print(json.dumps(analyze(data), allow_nan=False, indent=2))
    except (KeyError, TypeError, AttributeError, ValueError, OSError, InvalidOperation,
            OverflowError) as exc:
        parser.error(f"Invalid life cycle inventory: {exc}")

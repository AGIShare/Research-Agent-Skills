import argparse
import json
import sys
from pathlib import Path


def text(record, key):
    if not isinstance(record, dict) or not isinstance(record.get(key), str) or not record[key].strip():
        raise ValueError(f"Expected nonblank string for {key}")
    return record[key]


def rows(record, key):
    if not isinstance(record, dict) or not isinstance(record.get(key), list):
        raise ValueError(f"Expected list for {key}")
    return record[key]


def evaluate(data):
    scope = text(data, "scope")
    minimum = data.get("minimum", 2)
    if type(minimum) is not int or minimum < 1:
        raise ValueError("minimum must be a positive integer")

    def labels(name):
        items = rows(data, name)
        if not items or any(not isinstance(x, str) or not x.strip() or x.strip() != x for x in items):
            raise ValueError(f"Invalid labels for {name}")
        if len(set(items)) != len(items):
            raise ValueError(f"Duplicate labels for {name}")
        return items

    populations, outcomes = labels("populations"), labels("outcomes")
    if len(populations) * len(outcomes) > 100000:
        raise ValueError("Split maps larger than 100,000 cells")
    cells = {(p, o): {} for p in populations for o in outcomes}

    def pair(row):
        key = text(row, "population"), text(row, "outcome")
        if key not in cells:
            raise ValueError(f"Unknown, repeated exclusion or excluded pair {key}")
        return key

    if "exclude" in data:
        for row in rows(data, "exclude"):
            del cells[pair(row)]
    if not cells:
        raise ValueError("No eligible pairs")
    for row in rows(data, "observations"):
        cell = cells[pair(row)]
        study = text(row, "study")
        locations = cell.setdefault(study, [])
        at = text(row, "at")
        if at not in locations:
            locations.append(at)

    result = []
    for (population, outcome), studies in cells.items():
        n = len(studies)
        status = "empty" if n == 0 else "sparse" if n < minimum else "threshold_met"
        result.append({"population": population, "outcome": outcome, "count": n,
                       "status": status, "studies": studies})
    return {"scope": scope, "minimum": minimum, "cells": sorted(result, key=lambda r: r["count"])}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    try:
        result = evaluate(json.loads(args.input.read_text(encoding="utf-8-sig")))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    sys.stdout.buffer.write((json.dumps(result, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))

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
    claims, passages = {}, {}
    for claim in rows(data, "claims"):
        key = text(claim, "id")
        if key in claims:
            raise ValueError(f"Repeated claim ID {key}")
        claims[key] = {"claim": key, "text": text(claim, "text"), "excerpts": []}
    for source in rows(data, "sources"):
        key = text(source, "id"), text(source, "at")
        if key in passages:
            raise ValueError(f"Duplicate source locator {key}")
        passages[key] = text(source, "text")

    flags, seen = [], set()
    for row in rows(data, "evidence"):
        claim, source, at, quote, stance = (text(row, k) for k in ("claim", "source", "at", "quote", "stance"))
        if claim not in claims or stance not in {"supports", "challenges", "unclear"}:
            raise ValueError("Unknown claim or invalid stance")
        key = claim, source, at, quote
        if key in seen:
            raise ValueError("Duplicate evidence row for same claim")
        seen.add(key)
        passage = passages.get((source, at))
        item = {"source": source, "at": at, "quote": quote, "stance": stance}
        if row.get("caveat") is not None:
            item["caveat"] = text(row, "caveat")
        if passage is None or quote not in passage:
            reason = "missing_locator" if passage is None else "quote_mismatch"
            flags.append({"claim": claim, "reason": reason, **item})
            continue
        claims[claim]["excerpts"].append(item)
    for claim in claims.values():
        claim["source_count"] = len({item["source"] for item in claim["excerpts"]})
        claim["mixed_stances"] = {"supports", "challenges"} <= {item["stance"] for item in claim["excerpts"]}
    return {"matrix": list(claims.values()), "flagged": flags}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    try:
        result = evaluate(json.loads(args.input.read_text(encoding="utf-8-sig")))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    sys.stdout.buffer.write((json.dumps(result, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))

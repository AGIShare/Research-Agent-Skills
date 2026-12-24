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
    import unicodedata

    def normalize(key):
        return " ".join(unicodedata.normalize("NFKC", key).casefold().split())

    index, seen, refs = {}, set(), {}
    for ref in rows(data, "references"):
        ref_id = text(ref, "id")
        if ref_id in refs:
            raise ValueError(f"Duplicate reference ID {ref_id}")
        key = normalize(text(ref, "key"))
        refs[ref_id] = key
        index.setdefault(key, []).append(ref_id)
    result = {"matched": [], "missing": [], "ambiguous": []}
    for cite in rows(data, "citations"):
        raw = text(cite, "key")
        key = normalize(raw)
        seen.add(key)
        candidates = index.get(key, [])
        status = "missing" if not candidates else "matched" if len(candidates) == 1 else "ambiguous"
        result[status].append({"at": text(cite, "at"), "key": raw, "candidates": candidates})
    result["uncited"] = [i for i, key in refs.items() if key not in seen]
    result["duplicate_keys"] = {key: ids for key, ids in index.items() if len(ids) > 1}
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    try:
        result = evaluate(json.loads(args.input.read_text(encoding="utf-8-sig")))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    sys.stdout.buffer.write((json.dumps(result, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))

"""Check a revision ledger against supplied excerpts, without editing or sending anything."""
import json
import sys
import re
import unicodedata
from pathlib import Path


def clean(text):
    if not isinstance(text, str):
        raise ValueError("Text fields must be strings")
    return " ".join(unicodedata.normalize("NFC", text).split())


def audit(data):
    if not isinstance(data, dict) or not isinstance(data.get("comments"), list) or not data["comments"]:
        raise ValueError("Supply a nonempty comments list")
    sources = data.get("sources", {})
    replies = data.get("replies", [])
    if not isinstance(sources, dict) or not isinstance(replies, list):
        raise ValueError("Supply a source map and response list")
    if any(not clean(key) or not clean(text) for key, text in sources.items()):
        raise ValueError("Use nonempty source labels and text")
    indexed = {}

    def key(item):
        if not isinstance(item, dict) or not re.fullmatch(r"[A-Za-z0-9_-]+(?:\.[A-Za-z0-9_-]+)*", clean(item.get("id", ""))):
            raise ValueError("Use stable review IDs, e.g. R1.2")
        return clean(item["id"])

    for reply in replies:
        identifier = key(reply)
        if identifier in indexed:
            raise ValueError("Duplicate reply " + identifier)
        indexed[identifier] = reply
    rows = []
    seen = set()
    for comment in data["comments"]:
        identifier = key(comment)
        if identifier in seen or not clean(comment.get("text", "")):
            raise ValueError("Duplicate or empty comment " + identifier)
        seen.add(identifier)
        reply = indexed.get(identifier)
        issues, matched = [], []
        if not reply:
            issues.append("missing_reply")
        else:
            decision = clean(reply.get("decision", ""))
            if decision not in {"changed", "partial", "declined", "clarified"}:
                issues.append("choose_decision")
            if not clean(reply.get("response", "")):
                issues.append("missing_response")
            if decision in {"partial", "declined"} and not clean(reply.get("reason", "")):
                issues.append("missing_reason")
            evidence = reply.get("evidence", [])
            if not isinstance(evidence, list):
                raise ValueError("Evidence must be a list")
            if not evidence:
                issues.append("missing_evidence")
            manuscript = False
            for index, item in enumerate(evidence, 1):
                if not isinstance(item, dict):
                    raise ValueError("Provide source and quote per evidence item")
                source = item.get("source", "")
                quote = clean(item.get("quote", ""))
                issue = ""
                if not clean(source) or source not in sources:
                    issue = "unknown_location"
                elif not quote:
                    issue = "empty_quote"
                elif quote not in clean(sources[source]):
                    issue = "quote_not_found"
                elif clean(sources[source]).count(quote) > 1:
                    issue = "ambiguous_quote"
                else:
                    matched.append(source)
                    manuscript |= source.startswith("revision:") and bool(clean(source[9:]))
                if issue:
                    issues.append(f"evidence_{index}_{issue}")
            if decision in {"changed", "partial"} and not manuscript:
                issues.append("need_revision_location")
        rows.append({"id": identifier, "state": "open" if issues else "ready_for_human_review",
                     "issues": issues, "matched_sources": matched})
    return {"comments": len(rows), "open": sum(r["state"] == "open" for r in rows),
            "orphan_replies": sorted(set(indexed) - seen), "ledger": rows}


if __name__ == "__main__":
    try:
        if len(sys.argv) != 2:
            raise ValueError("Expected one JSON input path")
        data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8-sig"))
        print(json.dumps(audit(data), ensure_ascii=True, indent=2))
    except (ValueError, TypeError, KeyError, OSError) as exc:
        print(json.dumps({"error": str(exc)}))
        sys.exit(2)

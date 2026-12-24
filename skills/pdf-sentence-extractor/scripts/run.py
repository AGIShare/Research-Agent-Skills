"""Offline helper for pdf-sentence-extractor."""
import json
import sys
from pathlib import Path
import re


def analyze(data):
    if ("pdf" in data) == ("pages" in data):
        raise ValueError("Use either pages or pdf")
    if "pdf" in data:
        import pymupdf
        with pymupdf.open(data["pdf"]) as doc:
            if doc.needs_pass:
                raise ValueError("Encrypted PDF")
            pages = [p.get_text(sort=True) for p in doc]
    else:
        pages = data["pages"]
    if not isinstance(pages, list) or not pages:
        raise ValueError("Missing pages")
    rows, pending, blank = [], [], []


    def flush(complete):
        if pending:
            parts = [pages[p-1][a:b] for p, a, b in pending]
            display = parts[0]
            for part in parts[1:]:
                if re.search(r"[A-Za-z0-9]$", display) and re.match(r"[A-Za-z0-9]", part):
                    display += " "
                display += part
            rows.append({"text": "".join(parts), "display_text": display,
                         "spans": list(pending), "cross_page": len(pending) > 1,
                         "terminal": complete})
            pending.clear()


    for i, page in enumerate(pages, 1):
        if not isinstance(page, str):
            raise ValueError("Each page must be text")
        if not page.strip():
            blank.append(i)
            flush(False)
            continue
        start = 0
        for m in re.finditer(r'(?:[。！？]+|[.!?]+(?=[”"\x27)]*(?:\s|$)))[”"\x27）)]*', page):
            pending.append([i, start, m.end()])
            flush(True)
            start = m.end()
        if page[start:].strip():
            pending.append([i, start, len(page)])
    flush(False)
    return {"blank_or_scan": blank, "candidates": rows}


if __name__ == "__main__":
    try:
        if len(sys.argv) != 2:
            raise ValueError("Pass one JSON file")
        payload = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8-sig"))
        result = analyze(payload)
        print(json.dumps(result, allow_nan=False, indent=2))
    except (ValueError, TypeError, KeyError, OSError, IndexError, ArithmeticError) as exc:
        sys.exit(f"Invalid input: {exc}")

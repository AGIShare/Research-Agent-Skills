"""Offline helper for coefficient-plot."""
import json
import sys
from pathlib import Path
import math
from html import escape


def analyze(data):
    rows, ref = data["rows"], data["reference"]
    if not 1 <= len(rows) <= 80:
        raise ValueError("Use 1–80 rows")
    values = [ref]
    for r in rows:
        if not r["low"] <= r["b"] <= r["high"]:
            raise ValueError("Interval must contain the estimate")
        values.extend([r["low"], r["high"]])
    if not all(type(v) in (int, float) and math.isfinite(v) for v in values):
        raise ValueError("Expected finite numbers")
    lo, hi = min(values), max(values)
    if lo == hi:
        raise ValueError("No range")
    left = max(210, 42 + 15 * max(len(r["label"]) for r in rows))
    width = max(left+730, 24 * len(data["title"])+80,
                17 * (len(data["unit"])+len(data["interval"]))+80)
    end = width - 290
    bottom = 102 + len(rows) * 46
    h = bottom + 54


    def x(v):
        return round(left + (v-lo)/(hi-lo)*(end-left), 2)


    def label(pos, y, text, size=15, anchor="start"):
        return (f'<text x="{pos}" y="{y}" font-size="{size}" text-anchor="{anchor}">'
                f'{escape(text)}</text>')


    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {h}" role="img">',
           f'<title>{escape(data["title"])}</title>',
           '<rect width="100%" height="100%" fill="white"/>',
           '<g font-family="Arial, sans-serif" fill="#152e47">',
           label(22, 34, data["title"], 23),
           label(22, 63, data["unit"] + " · " + data["interval"])]
    for i in range(5):
        v = lo + (hi-lo)*i/4
        svg += [f'<path d="M{x(v)} 85 V{bottom}" stroke="#d9e3ed"/>',
                label(x(v), bottom+26, f"{v:.3g}", 13, "middle")]
    svg.append(f'<path d="M{x(ref)} 85 V{bottom}" stroke="#475b6c" stroke-dasharray="5 4"/>')
    for i, r in enumerate(rows):
        y = 110 + i*46
        a, b, c = r["low"], r["b"], r["high"]
        svg += [label(22, y+5, r["label"]),
                f'<path d="M{x(a)} {y} H{x(c)}" stroke="#087869" stroke-width="3"/>',
                f'<circle cx="{x(b)}" cy="{y}" r="6" fill="#075d54"/>',
                label(end+25, y+5, f"{b:.4g} [{a:.4g}, {c:.4g}]", 14)]
    return {"svg": "".join(svg + ["</g></svg>"])}


if __name__ == "__main__":
    try:
        if len(sys.argv) != 2:
            raise ValueError("Pass one JSON file")
        payload = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8-sig"))
        result = analyze(payload)
        print(json.dumps(result, allow_nan=False, indent=2))
    except (ValueError, TypeError, KeyError, OSError, IndexError, ArithmeticError) as exc:
        sys.exit(f"Invalid input: {exc}")

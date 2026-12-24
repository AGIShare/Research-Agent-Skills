"""Review a supplied Stata bundle inventory without invoking Stata or reading referenced files."""
import json
import posixpath
import re
import sys
from pathlib import Path


def path_key(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Use nonempty bundle-relative file names")
    key = posixpath.normpath(value.replace("\\", "/"))
    if key in (".", "..") or key.startswith(("../", "/", "~")) or ":" in key:
        raise ValueError("Inventory paths must stay inside the bundle")
    return key


def statements(text):
    """Strip uncomplicated comments and join /// lines, keeping the first line number."""
    block = False
    pending = ""
    for number, raw in enumerate(text.splitlines(), 1):
        if not block and raw.lstrip().startswith("*"):
            continue
        quoted = joined = False
        out = ""
        i = 0
        while i < len(raw):
            if block:
                end = raw.find("*/", i)
                if end < 0:
                    break
                block, i = False, end + 2
            elif not quoted and raw.startswith("/*", i):
                block, i, out = True, i + 2, out + " "
            elif not quoted and raw.startswith("//", i):
                joined = raw.startswith("///", i)
                break
            else:
                if raw[i] == '"':
                    quoted = not quoted
                out += raw[i]
                i += 1
        if not pending:
            start = number
        pending += out.strip()
        if joined:
            pending += " "
        elif pending:
            yield start, pending
            pending = ""
    if pending or block:
        yield len(text.splitlines()), "#incomplete"


INPUT = re.compile(r'^(do|run|include|use|import delimited|import excel)\s+(?:using\s+)?(?:"([^"]+)"|([^,\s]+))', re.I)
PREFIX = re.compile(r"^(?:(?:quietly|qui|capture|cap|noisily|noi)\s+)+", re.I)
RANDOM = re.compile(r"\b(?:runiform|rnormal|rbinomial)\s*\(|^(?:bootstrap|bsample|sample|simulate|permute)\b", re.I)
PACKAGES = {"reghdfe": "reghdfe", "esttab": "estout", "eststo": "estout", "estout": "estout",
            "outreg2": "outreg2", "ivreg2": "ivreg2", "winsor2": "winsor2", "ftools": "ftools"}


def audit(data):
    if not isinstance(data, dict) or not isinstance(data.get("scripts"), dict) or not data["scripts"]:
        raise ValueError("Provide scripts as a nonempty path-to-text mapping")
    scripts = {path_key(k): v for k, v in data["scripts"].items()}
    if len(scripts) != len(data["scripts"]) or any(not isinstance(v, str) or not v.strip() for v in scripts.values()):
        raise ValueError("Provide distinct paths and nonempty script text")
    entry = path_key(data["entry"])
    files, packages = data.get("files", []), data.get("packages", {})
    if entry not in scripts or not isinstance(files, list) or not isinstance(packages, dict):
        raise ValueError("Check entry, files and packages")
    inventory = {path_key(f) for f in files}
    issues = []
    for file, text in sorted(scripts.items()):
        seeded = versioned = changed_dir = False

        def flag(code, detail=""):
            issues.append({"file": file, "line": line, "code": code, "detail": detail})

        for line, raw in statements(text):
            stmt = PREFIX.sub("", raw).strip()
            if not stmt:
                continue
            cmd = re.split(r"[\s,:]", stmt.lower())[0]
            if cmd in {"#delimit", "#incomplete"}:
                flag("manual_parse")
            if re.match(r"^version\s+\d", stmt, re.I):
                versioned = True
            if re.match(r"^set\s+seed\s+\d+\b", stmt, re.I):
                seeded = True
            if RANDOM.search(stmt) and not seeded and not re.search(r"\bseed\(\d+\)", stmt, re.I):
                flag("check_seed_scope")
            if cmd in PACKAGES:
                package = PACKAGES[cmd]
                pin = packages.get(package)
                if not isinstance(pin, str) or not pin.strip():
                    flag("document_dependency", package)
            if cmd in {"cd", "chdir"}:
                changed_dir = True
                flag("working_directory_changed")
            if re.match(r"^(ssc|net)\s+install\b", stmt, re.I):
                flag("live_install")
            if re.search(r"(?:^|[\s\"'])(?:[a-zA-Z]:[\\/]|\\\\|/|~/)", stmt):
                flag("possible_machine_path")
            match = INPUT.match(stmt)
            if not match:
                continue
            action, quoted, plain = match.groups()
            ref = quoted or plain
            if "://" in ref:
                flag("external_source")
                continue
            if changed_dir or "$" in ref or chr(96) in ref or re.search(r"\susing\s", stmt, re.I) and action.lower() == "use":
                flag("resolve_input_manually")
                continue
            try:
                key = path_key(ref)
            except ValueError:
                flag("outside_bundle")
                continue
            called = action.lower() in {"do", "run", "include"}
            if not posixpath.splitext(key)[1] and (called or action.lower() == "use"):
                key += ".do" if called else ".dta"
            if key not in (scripts if called else inventory):
                flag("script_not_listed" if called else "input_not_listed", key)
        if file == entry and not versioned:
            line = 1
            flag("check_stata_version")
    return {"scripts_reviewed": len(scripts), "finding_count": len(issues), "findings": issues}


if __name__ == "__main__":
    try:
        if len(sys.argv) != 2:
            raise ValueError("Expected one JSON input path")
        data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8-sig"))
        print(json.dumps(audit(data), ensure_ascii=True, indent=2))
    except (ValueError, TypeError, KeyError, OSError) as exc:
        print(json.dumps({"error": str(exc)}))
        sys.exit(2)

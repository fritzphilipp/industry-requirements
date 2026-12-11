"""Check requirements/requirements.csv against requirements/schema.json.

Usage: python scripts/validate.py
Exit code 1 on errors; warnings are printed but do not fail the check.
Runs automatically on every pull request and before each deployment.
"""
import csv
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
REQ = ROOT / "requirements" / "requirements.csv"
SRC = ROOT / "requirements" / "sources.csv"
SCHEMA = json.loads((ROOT / "requirements" / "schema.json").read_text(encoding="utf-8"))

FIELDS = [f["name"] for f in SCHEMA["fields"]]
MANDATORY = [f["name"] for f in SCHEMA["fields"] if f["obligation"] == "mandatory"]
RECOMMENDED = [f["name"] for f in SCHEMA["fields"] if f["obligation"] == "recommended"]
ENUMS = {f["name"]: set(f["values"]) for f in SCHEMA["fields"] if "values" in f}
MULTI = [f["name"] for f in SCHEMA["fields"] if f.get("multiple")]
META = "Meta-requirement"
ID_RE = re.compile(r"^(LBA|CDR|ACG|DQD|FI|INM|UI)-\d{2}$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def split(value):
    return [v.strip() for v in value.split(";") if v.strip()]


def main():
    errors, warnings = [], []
    with open(SRC, encoding="utf-8") as f:
        source_codes = {r["Code"] for r in csv.DictReader(f)}
    with open(REQ, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != FIELDS:
            errors.append(f"Header mismatch with schema.json.\n  expected: {FIELDS}\n  found:    {reader.fieldnames}")
        rows = list(reader)

    ids = [r["identifier"] for r in rows]
    metas = {r["identifier"] for r in rows if r["level"] == META}
    seen = set()
    for line, r in enumerate(rows, start=2):
        rid = r["identifier"] or f"<line {line}>"
        where = f"{rid} (line {line})"
        is_meta = r["level"] == META
        withdrawn = r["status"] == "Withdrawn"

        for field in MANDATORY:
            if not r.get(field, "").strip():
                errors.append(f"{where}: mandatory field '{field}' is empty")
        if rid in seen:
            errors.append(f"{where}: duplicate identifier")
        seen.add(rid)
        if not ID_RE.match(rid):
            errors.append(f"{where}: identifier must look like LBA-01")
        elif not r["subject"].startswith(rid.split("-")[0] + " – "):
            errors.append(f"{where}: subject (category) does not match the identifier prefix")
        for field, allowed in ENUMS.items():
            value = r.get(field, "")
            if value and value not in allowed:
                errors.append(f"{where}: '{field}' = '{value}' not in {sorted(allowed)}")

        # level-specific obligations
        if not is_meta and not r["status"]:
            errors.append(f"{where}: status is mandatory for requirements")
        if is_meta and r["isPartOf"]:
            errors.append(f"{where}: a meta-requirement cannot be part of another one (isPartOf must be empty)")
        if not is_meta and not withdrawn and not r["isPartOf"]:
            errors.append(f"{where}: isPartOf is mandatory for active requirements")
        if r["isPartOf"] and r["isPartOf"] not in metas:
            errors.append(f"{where}: isPartOf '{r['isPartOf']}' is not a meta-requirement")
        if is_meta and not withdrawn and not any(c["isPartOf"] == rid and c["status"] != "Withdrawn" for c in rows):
            warnings.append(f"{where}: meta-requirement has no active sub-requirements")
        if r["isReplacedBy"]:
            if not withdrawn:
                errors.append(f"{where}: isReplacedBy is only allowed for withdrawn entries")
            if r["isReplacedBy"] not in ids:
                errors.append(f"{where}: isReplacedBy refers to unknown identifier '{r['isReplacedBy']}'")

        # references
        for code in split(r["source"]):
            if code not in source_codes:
                errors.append(f"{where}: unknown source code '{code}' (add it to sources.csv)")
        for ref in split(r["relation"]):
            if ref not in ids:
                errors.append(f"{where}: relation refers to unknown identifier '{ref}'")
        for field in ("created", "modified"):
            if r[field] and not DATE_RE.match(r[field]):
                errors.append(f"{where}: '{field}' must be YYYY-MM-DD")
        if r["status"] not in ("", "Not covered", "Withdrawn") and not r["statusScope"]:
            warnings.append(f"{where}: statusScope is empty")
        missing = [f for f in RECOMMENDED if not r[f].strip()]
        if missing:
            warnings.append(f"{where}: recommended fields empty: {', '.join(missing)}")

    for w in warnings:
        print("WARNING:", w)
    for e in errors:
        print("ERROR:  ", e)
    print(f"\n{len(rows)} entries checked: {len(errors)} errors, {len(warnings)} warnings")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())

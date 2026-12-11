"""Check requirements/requirements.csv and requirements/sources.csv for consistency.

Usage: python scripts/validate.py
Exit code 1 on errors; warnings are printed but do not fail the check.
Run automatically on every pull request (see .github/workflows/validate.yml).
"""
import csv
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
REQ = ROOT / "requirements" / "requirements.csv"
SRC = ROOT / "requirements" / "sources.csv"

FIELDS = ["Identifier", "Title", "Description", "Rationale", "Category", "Req. Type", "Role",
          "Priority", "Status", "Status Scope", "Addressing Services", "Sources",
          "Related Requirements", "Possible Solution", "Validation of Goal", "Responsibility",
          "Creator", "Origination Institute", "Date of Creation", "Last Modified"]
REQUIRED = ["Identifier", "Title", "Description", "Category", "Req. Type", "Role",
            "Priority", "Status", "Sources"]
RECOMMENDED = ["Creator", "Origination Institute", "Date of Creation"]
CATEGORIES = {
    "LBA": "Legal basis and agreements",
    "CDR": "Confidentiality and disclosure risk",
    "ACG": "Access control and governance",
    "DQD": "Data quality and documentation",
    "FI": "Findability and interoperability",
    "INM": "Incentives and motivation",
    "UI": "User interface",
}
ENUMS = {
    "Req. Type": {"Functional", "Non-functional"},
    "Role": {"Data provider", "Data user", "Both roles"},
    "Priority": {"Must", "Should", "Could", "Won't (this phase)"},
    "Status": {"Implemented", "Implemented in parts", "In development", "Planned",
               "Under discussion", "Not covered", "Withdrawn"},
    "Status Scope": {"", "NFDI4Energy", "NFDI", "Other"},
}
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
            errors.append(f"Header mismatch.\n  expected: {FIELDS}\n  found:    {reader.fieldnames}")
        rows = list(reader)

    ids = [r["Identifier"] for r in rows]
    seen = set()
    for line, r in enumerate(rows, start=2):
        rid = r["Identifier"] or f"<line {line}>"
        where = f"{rid} (line {line})"
        for field in REQUIRED:
            if not r.get(field, "").strip():
                errors.append(f"{where}: required field '{field}' is empty")
        if rid in seen:
            errors.append(f"{where}: duplicate Identifier")
        seen.add(rid)
        if not ID_RE.match(rid):
            errors.append(f"{where}: Identifier must look like LBA-01")
        else:
            prefix = rid.split("-")[0]
            expected = f"{prefix} – {CATEGORIES[prefix]}"
            if r["Category"] != expected:
                errors.append(f"{where}: Category must be '{expected}'")
        for field, allowed in ENUMS.items():
            if r.get(field, "") not in allowed:
                errors.append(f"{where}: '{field}' = '{r.get(field)}' not in {sorted(allowed)}")
        for code in split(r["Sources"]):
            if code not in source_codes:
                errors.append(f"{where}: unknown source code '{code}' (add it to sources.csv)")
        for ref in split(r["Related Requirements"]):
            if ref not in ids:
                errors.append(f"{where}: Related Requirements refers to unknown ID '{ref}'")
        for field in ("Date of Creation", "Last Modified"):
            if r[field] and not DATE_RE.match(r[field]):
                errors.append(f"{where}: '{field}' must be YYYY-MM-DD")
        if r["Status"] != "Not covered" and r["Status"] != "Withdrawn" and not r["Status Scope"]:
            warnings.append(f"{where}: Status Scope is empty")
        missing = [f for f in RECOMMENDED if not r[f].strip()]
        if missing:
            warnings.append(f"{where}: recommended fields empty: {', '.join(missing)}")

    for w in warnings:
        print("WARNING:", w)
    for e in errors:
        print("ERROR:  ", e)
    print(f"\n{len(rows)} requirements checked: {len(errors)} errors, {len(warnings)} warnings")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())

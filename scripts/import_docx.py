"""One-off import of the requirements catalogue from the Word version of D3.1.2.2.

Usage: python scripts/import_docx.py <deliverable.docx>

Reads the catalogue tables (ID | Requirement | Prioritisation | Status), the
coverage table and Appendix A and writes requirements/requirements.csv and
requirements/sources.csv. Tracked changes are read as accepted (insertions
kept, deletions dropped). After the initial import the CSV files are the
master copy; do not re-run this script over edited CSVs.

Note: this script produces the schema of the first import (v1.0.0). Since v1.1.0
the columns are named after DCMI Metadata Terms (see requirements/schema.json).
"""
import collections
import csv
import pathlib
import re
import sys

from docx import Document

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t"
ROOT = pathlib.Path(__file__).resolve().parents[1]
CATEGORIES = {
    "LBA": "Legal basis and agreements",
    "CDR": "Confidentiality and disclosure risk",
    "ACG": "Access control and governance",
    "DQD": "Data quality and documentation",
    "FI": "Findability and interoperability",
    "INM": "Incentives and motivation",
    "UI": "User interface",
}
# Coverage table "Requirements addressed by existing services" (D3.1.2.2)
SERVICES = {
    "LDM4Energy": {"implemented": "DQD-01 DQD-05 DQD-06 FI-01 FI-02 FI-03 FI-05 ACG-05",
                   "planned": "ACG-03 ACG-04 ACG-06 LBA-05 INM-04"},
    "Anonymisation service": {"in development": "CDR-01"},
    "IAM4NFDI": {"planned": "ACG-01 ACG-02"},
    "Open Energy Platform": {"implemented": "FI-01 FI-02 FI-04 FI-05 UI-02"},
    "Competence Service": {"in development": "INM-02"},
    "Resource Collection": {"in development": "INM-03 LBA-01", "planned": "CDR-02"},
    "Virtual Legal Assistant": {"implemented": "LBA-04"},
    "Licence guidance (Public License Selector, Hirth 2020)": {"implemented": "LBA-02"},
    "Dena Use Case Energie": {"implemented": "CDR-02"},
    "ODRL Builder": {"in development": "LBA-01"},
    "Confidential Data Sharing Service": {"in development": "UI-01 UI-03", "planned": "UI-04 UI-05"},
}
# Suggestions from "Must and Should requirements without current coverage"
SOLUTIONS = {
    "LBA-02": "Offer a decision aid that maps the intended degree of openness and the sensitivity of a dataset onto a concrete licence recommendation, building on existing generic guidance (Public License Selector, Hirth 2020).",
    "LBA-03": "In the short term, guidance on the NDA process; in the long term, legally reviewed ready-to-use templates.",
    "INM-01": "Display the name of the sharing organisation and offer participation in a badge programme (awarded according to criteria such as data and metadata quality or scope).",
}
FIELDS = ["Identifier", "Title", "Description", "Rationale", "Category", "Req. Type", "Role",
          "Priority", "Status", "Status Scope", "Addressing Services", "Sources",
          "Related Requirements", "Possible Solution", "Validation of Goal", "Responsibility",
          "Creator", "Origination Institute", "Date of Creation", "Last Modified"]
ID_RE = r"\b(?:LBA|CDR|ACG|DQD|FI|INM|UI)-\d\d\b"


def ptext(p):
    return "".join(t.text or "" for t in p._p.iter(W))


def ctext(cell):
    return " ".join(ptext(p) for p in cell.paragraphs).split()


def split_statement(body):
    protected = body.replace("e.g. ", "e.g. ").replace("i.e. ", "i.e. ")
    m = re.match(r"(.+?\.)[ \t\n]+([A-Z].*)$", protected, re.S)
    stmt, rat = (m.group(1), m.group(2)) if m else (protected, "")
    return stmt.replace(" ", " "), rat.replace(" ", " ")


def main(path):
    doc = Document(path)
    svc = collections.defaultdict(list)
    for name, by_status in SERVICES.items():
        for status, ids in by_status.items():
            for rid in ids.split():
                svc[rid].append(f"{name} ({status})")
    rows, sources = [], []
    for t in doc.tables:
        hdr = [" ".join(ctext(c)) for c in t.rows[0].cells]
        if hdr == ["Code", "Source", "Description"]:
            sources = [[" ".join(ctext(c)) for c in r.cells] for r in t.rows[1:]]
        if hdr[:2] != ["ID", "Requirement"] or not hdr[2].startswith("Prior"):
            continue
        for r in t.rows[1:]:
            c = r.cells
            rid = " ".join(ctext(c[0]))
            paras = [ptext(p).strip() for p in c[1].paragraphs if ptext(p).strip()]
            title, meta = paras[0], paras[-1]
            body = " ".join(paras[1:-1])
            stmt, rationale = split_statement(body)
            typ, role, src = re.match(r"Type:\s*(.+?)\s*·\s*Role:\s*(.+?)\s*·\s*Sources:\s*(.+)", meta).groups()
            status_raw = " ".join(ctext(c[3]))
            sm = re.match(r"(.+?)\s*\((.+)\)$", status_raw)
            status, scope = (sm.group(1), sm.group(2)) if sm else (status_raw, "")
            cat = rid.split("-")[0]
            rows.append({
                "Identifier": rid, "Title": title, "Description": stmt, "Rationale": rationale,
                "Category": f"{cat} – {CATEGORIES[cat]}",
                "Req. Type": typ.capitalize(), "Role": role[0].upper() + role[1:],
                "Priority": " ".join(ctext(c[2])), "Status": status, "Status Scope": scope,
                "Addressing Services": "; ".join(svc.get(rid, [])),
                "Sources": "; ".join(s.strip() for s in src.split(",")),
                "Related Requirements": "; ".join(sorted(set(re.findall(ID_RE, body)) - {rid})),
                "Possible Solution": SOLUTIONS.get(rid, ""), "Validation of Goal": "",
                "Responsibility": "TA3 – Measure 3.1", "Creator": "", "Origination Institute": "",
                "Date of Creation": "", "Last Modified": "",
            })
    out = ROOT / "requirements"
    with open(out / "requirements.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    with open(out / "sources.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Code", "Source", "Description"])
        w.writerows(sources)
    print(f"{len(rows)} requirements, {len(sources)} sources written to {out}")


if __name__ == "__main__":
    main(sys.argv[1])

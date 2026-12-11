"""Generate text versions of the catalogue from the CSV files.

Usage:
  python scripts/build_catalogue.py            # writes docs/content/catalogue.md
  python scripts/build_catalogue.py --docx out.docx
                                               # additionally writes a Word file with the
                                               # overview and catalogue tables for the deliverable

The Markdown page is rebuilt on every deployment, so the website and the
deliverable text are generated from the same source.
"""
import argparse
import collections
import csv
import datetime
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
REQ = ROOT / "requirements" / "requirements.csv"
SRC = ROOT / "requirements" / "sources.csv"
OUT_MD = ROOT / "docs" / "content" / "catalogue.md"
PRIORITIES = ["Must", "Should", "Could", "Won't (this phase)"]


def load():
    with open(REQ, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    with open(SRC, encoding="utf-8") as f:
        sources = list(csv.DictReader(f))
    groups = collections.OrderedDict()
    for r in rows:
        groups.setdefault(r["Category"], []).append(r)
    return rows, sources, groups


def status_label(r):
    return f"{r['Status']} ({r['Status Scope']})" if r["Status Scope"] else r["Status"]


def summary(rows):
    p = collections.Counter(r["Priority"] for r in rows)
    s = collections.Counter(r["Status"] for r in rows)
    pr = ", ".join(f"{p[k]} {k}" for k in PRIORITIES if p[k])
    st = ", ".join(f"{v} {k.lower()}" for k, v in s.most_common())
    return f"Of the {len(rows)} requirements, {pr}. By status: {st}."


def md_escape(text):
    return text.replace("|", "\\|")


def build_md(rows, sources, groups):
    out = ["---", "hide:", "  - navigation", "---", "",
           "# Requirements catalogue (text view)", "",
           "!!! info \"Generated page\"",
           "    This page is generated from `requirements/requirements.csv` on every update. "
           "Edit the CSV, not this page. For filtering and search use the "
           "[interactive table](requirements-table.md).", "",
           summary(rows), "", "## Overview", "",
           "| Category | Requirements | of which Must |", "|---|---:|---:|"]
    for cat, items in groups.items():
        out.append(f"| {cat} | {len(items)} | {sum(r['Priority'] == 'Must' for r in items)} |")
    out.append(f"| **Total** | **{len(rows)}** | **{sum(r['Priority'] == 'Must' for r in rows)}** |")
    for cat, items in groups.items():
        out += ["", f"## {cat}", ""]
        for r in items:
            out += [f"### {r['Identifier']} – {r['Title']} {{ #{r['Identifier']} }}", "",
                    f"**Priority:** {r['Priority']} · **Status:** {status_label(r)}", "",
                    r["Description"] + (" " + r["Rationale"] if r["Rationale"] else ""), ""]
            meta = f"*Type: {r['Req. Type'].lower()} · Role: {r['Role'].lower()} · Sources: {r['Sources'].replace(';', ',')}*"
            out.append(meta)
            if r["Addressing Services"]:
                out += ["", f"Addressed by: {r['Addressing Services']}"]
            if r["Possible Solution"]:
                out += ["", f"Possible solution: {r['Possible Solution']}"]
    out += ["", "## Source codes", "", "| Code | Source | Description |", "|---|---|---|"]
    for s in sources:
        out.append(f"| {s['Code']} | {md_escape(s['Source'])} | {md_escape(s['Description'])} |")
    text = "\n".join(out) + "\n"
    # write only on change, so that `mkdocs serve` does not rebuild in a loop
    if not OUT_MD.exists() or OUT_MD.read_text(encoding="utf-8") != text:
        OUT_MD.write_text(text, encoding="utf-8")
        print(f"wrote {OUT_MD.relative_to(ROOT)}")


def build_docx(rows, groups, path):
    from docx import Document
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.shared import Cm, Pt

    doc = Document()
    style = doc.styles["Normal"]
    style.font.size = Pt(10)
    doc.add_paragraph(f"Generated from requirements.csv on {datetime.date.today().isoformat()}. "
                      "Copy the tables into the deliverable template.")
    doc.add_heading("Overview", level=2)
    t = doc.add_table(rows=1, cols=3)
    t.style = "Table Grid"
    for cell, text in zip(t.rows[0].cells, ["Category", "Number", "of which Must"]):
        cell.text = text
        cell.paragraphs[0].runs[0].bold = True
    for cat, items in groups.items():
        c = t.add_row().cells
        c[0].text, c[1].text = cat, str(len(items))
        c[2].text = str(sum(r["Priority"] == "Must" for r in items))
    c = t.add_row().cells
    c[0].text, c[1].text = "Total", str(len(rows))
    c[2].text = str(sum(r["Priority"] == "Must" for r in rows))
    doc.add_paragraph(summary(rows))
    for cat, items in groups.items():
        doc.add_heading(cat, level=2)
        t = doc.add_table(rows=1, cols=4)
        t.style = "Table Grid"
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        for cell, text in zip(t.rows[0].cells, ["ID", "Requirement", "Prioritisation", "Status"]):
            cell.text = text
            cell.paragraphs[0].runs[0].bold = True
        for r in items:
            c = t.add_row().cells
            c[0].text = r["Identifier"]
            c[1].paragraphs[0].add_run(r["Title"]).bold = True
            c[1].add_paragraph(r["Description"] + (" " + r["Rationale"] if r["Rationale"] else ""))
            c[1].add_paragraph().add_run(
                f"Type: {r['Req. Type'].lower()} · Role: {r['Role'].lower()} · "
                f"Sources: {r['Sources'].replace(';', ',')}").italic = True
            c[2].text = r["Priority"]
            c[3].text = status_label(r)
        for row in t.rows:
            for cell, width in zip(row.cells, [Cm(1.6), Cm(10.4), Cm(2.0), Cm(2.6)]):
                cell.width = width
    doc.save(path)
    print(f"wrote {path}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--docx", help="also write the catalogue tables to this Word file")
    args = ap.parse_args()
    data = load()
    build_md(*data)
    if args.docx:
        build_docx(data[0], data[2], args.docx)

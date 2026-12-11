"""Generate text versions of the catalogue from the CSV files.

Usage:
  python scripts/build_catalogue.py            # writes docs/content/catalogue.md
  python scripts/build_catalogue.py --docx out.docx
                                               # additionally writes a Word file with the
                                               # overview, structure and catalogue tables for the deliverable

The Markdown page is rebuilt on every deployment, so the website and the
deliverable text are generated from the same source.
"""
import argparse
import collections
import csv
import datetime
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
REQ = ROOT / "requirements" / "requirements.csv"
SRC = ROOT / "requirements" / "sources.csv"
OUT_MD = ROOT / "docs" / "content" / "catalogue.md"
OUT_JSONLD = ROOT / "docs" / "data" / "requirements.jsonld"
SCHEMA = json.loads((ROOT / "requirements" / "schema.json").read_text(encoding="utf-8"))
SITE = "https://fritzphilipp.github.io/industry-requirements/"
PRIORITIES = ["Must", "Should", "Could", "Won't (this phase)"]
META = "Meta-requirement"


def load():
    with open(REQ, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    with open(SRC, encoding="utf-8") as f:
        sources = list(csv.DictReader(f))
    return rows, sources


def is_meta(r):
    return r["level"] == META


def active(rows):
    return [r for r in rows if r["status"] != "Withdrawn"]


def concrete(rows):
    """Active requirements on the lower level (what the counts in the deliverable refer to)."""
    return [r for r in active(rows) if not is_meta(r)]


def children(rows, rid):
    return [r for r in active(rows) if r["isPartOf"] == rid]


def by_category(rows):
    groups = collections.OrderedDict()
    for r in rows:
        groups.setdefault(r["subject"], []).append(r)
    return groups


def status_label(r, rows=None):
    if is_meta(r) and rows is not None:
        kids = children(rows, r["identifier"])
        done = sum(k["status"] in ("Implemented", "Implemented in parts") for k in kids)
        derived = f"{done} of {len(kids)} sub-requirements implemented (fully or in parts)"
        if r["status"]:
            return f"{r['status']} ({r['statusScope']}); {derived}" if r["statusScope"] else f"{r['status']}; {derived}"
        return derived
    return f"{r['status']} ({r['statusScope']})" if r["statusScope"] else r["status"]


def summary(rows):
    req = concrete(rows)
    metas = [r for r in active(rows) if is_meta(r)]
    p = collections.Counter(r["priority"] for r in req)
    s = collections.Counter(r["status"] for r in req)
    pr = ", ".join(f"{p[k]} {k}" for k in PRIORITIES if p[k])
    st = ", ".join(f"{v} {k.lower()}" for k, v in s.most_common())
    withdrawn = len(rows) - len(active(rows))
    return (f"The catalogue contains {len(metas)} meta-requirements and {len(req)} requirements. "
            f"Of the requirements, {pr}. By status: {st}. "
            f"{withdrawn} former requirements have been withdrawn and are listed at the end.")


def md_escape(text):
    return text.replace("|", "\\|")


def text_of(r):
    return r["description"] + (" " + r["rationale"] if r["rationale"] else "")


def build_md(rows, sources):
    act = active(rows)
    groups = by_category(act)
    out = ["---", "hide:", "  - navigation", "---", "",
           "# Requirements catalogue (text view)", "",
           "!!! info \"Generated page\"",
           "    This page is generated from `requirements/requirements.csv` on every update. "
           "Edit the CSV, not this page. For filtering and search use the "
           "[interactive table](requirements-table.md).", "",
           summary(rows), "", "## Overview", "",
           "| Category | Meta-requirements | Requirements | of which Must |", "|---|---:|---:|---:|"]
    for cat, items in groups.items():
        req = [r for r in items if not is_meta(r)]
        out.append(f"| {cat} | {sum(map(is_meta, items))} | {len(req)} | {sum(r['priority'] == 'Must' for r in req)} |")
    req = concrete(rows)
    out.append(f"| **Total** | **{sum(map(is_meta, act))}** | **{len(req)}** | **{sum(r['priority'] == 'Must' for r in req)}** |")

    out += ["", "## Structure", "",
            "Each meta-requirement states a goal; the requirements below it are the concrete, implementable "
            "steps towards that goal. A requirement may belong to a meta-requirement of another category.", ""]
    for m in (r for r in act if is_meta(r)):
        out.append(f"- **[{m['identifier']}](#{m['identifier']}) {m['title']}**")
        for c in children(rows, m["identifier"]):
            out.append(f"    - [{c['identifier']}](#{c['identifier']}) {c['title']} · {c['priority']} · {c['status']}")
    orphans = [r for r in req if not r["isPartOf"]]
    if orphans:
        out.append("- *Not yet assigned:* " + ", ".join(f"[{r['identifier']}](#{r['identifier']})" for r in orphans))

    for cat, items in groups.items():
        out += ["", f"## {cat}", ""]
        for r in items:
            tag = " (meta-requirement)" if is_meta(r) else ""
            out += [f"### {r['identifier']} – {r['title']}{tag} {{ #{r['identifier']} }}", "",
                    f"**Priority:** {r['priority']} · **Status:** {status_label(r, rows)}"
                    + (f" · **Part of:** [{r['isPartOf']}](#{r['isPartOf']})" if r["isPartOf"] else ""), "",
                    text_of(r), "",
                    f"*Type: {r['type'].lower()} · Role: {r['audience'].lower()} · Sources: {r['source'].replace(';', ',')}*"]
            if is_meta(r):
                kids = children(rows, r["identifier"])
                out += ["", "Sub-requirements: " + ", ".join(f"[{k['identifier']}](#{k['identifier']})" for k in kids)]
            if r["addressingServices"]:
                out += ["", f"Addressed by: {r['addressingServices']}"]
            if r["possibleSolution"]:
                out += ["", f"Possible solution: {r['possibleSolution']}"]

    withdrawn = [r for r in rows if r["status"] == "Withdrawn"]
    if withdrawn:
        out += ["", "## Withdrawn requirements", "",
                "IDs of withdrawn requirements are not reused.", "",
                "| ID | Title | Reason |", "|---|---|---|"]
        for r in withdrawn:
            reason = r["rationale"].split("Withdrawn after", 1)
            reason = ("Withdrawn after" + reason[1]) if len(reason) == 2 else r["rationale"]
            if r["isReplacedBy"]:
                reason += f" Replaced by [{r['isReplacedBy']}](#{r['isReplacedBy']})."
            out.append(f"| {r['identifier']} {{ #{r['identifier']} }} | {md_escape(r['title'])} | {md_escape(reason)} |")

    out += ["", "## Source codes", "", "| Code | Source | Description |", "|---|---|---|"]
    for s in sources:
        out.append(f"| {s['Code']} | {md_escape(s['Source'])} | {md_escape(s['Description'])} |")
    # write only on change, so that `mkdocs serve` does not rebuild in a loop
    write_if_changed(OUT_MD, "\n".join(out) + "\n")


def write_if_changed(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists() or path.read_text(encoding="utf-8") != text:
        path.write_text(text, encoding="utf-8")
        print(f"wrote {path.relative_to(ROOT)}")


def build_jsonld(rows):
    """Export the catalogue as JSON-LD with DCMI Metadata Terms. Each requirement gets an
    HTTP URI (its anchor on the requirements table page)."""
    base = SITE + "content/requirements-table/#"
    context = dict(SCHEMA["namespaces"])
    refs = {"isPartOf", "relation", "isReplacedBy"}
    for f in SCHEMA["fields"]:
        if f["name"] == "identifier":
            continue
        entry = {"@id": f["term"]}
        if f["name"] in refs:
            entry["@type"] = "@id"
        if f["name"] in ("created", "modified"):
            entry["@type"] = "http://www.w3.org/2001/XMLSchema#date"
        context[f["name"]] = entry
    context["identifier"] = "dcterms:identifier"
    context["hasPart"] = {"@id": "dcterms:hasPart", "@type": "@id"}
    graph = []
    for r in rows:
        node = {"@id": base + r["identifier"]}
        for f in SCHEMA["fields"]:
            value = r[f["name"]]
            if not value:
                continue
            if f["name"] in refs:
                value = [base + v.strip() for v in value.split(";") if v.strip()]
                value = value[0] if len(value) == 1 else value
            elif f.get("multiple"):
                value = [v.strip() for v in value.split(";") if v.strip()]
            node[f["name"]] = value
        graph.append(node)
    catalogue = {"@id": SITE, **SCHEMA["catalogue"], "hasPart": [base + r["identifier"] for r in rows]}
    doc = {"@context": context, "@graph": [catalogue] + graph}
    write_if_changed(OUT_JSONLD, json.dumps(doc, ensure_ascii=False, indent=2) + "\n")


def build_docx(rows, path):
    from docx import Document
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Cm, Pt

    def shade(cell, fill="E7E6E6"):
        tcPr = cell._tc.get_or_add_tcPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), fill)
        tcPr.append(shd)

    def header(t, labels):
        for cell, text in zip(t.rows[0].cells, labels):
            cell.text = text
            cell.paragraphs[0].runs[0].bold = True

    doc = Document()
    doc.styles["Normal"].font.size = Pt(10)
    doc.add_paragraph(f"Generated from requirements.csv on {datetime.date.today().isoformat()}. "
                      "Copy the tables into the deliverable template.")
    act = active(rows)
    groups = by_category(act)

    doc.add_heading("Overview", level=2)
    t = doc.add_table(rows=1, cols=4); t.style = "Table Grid"
    header(t, ["Category", "Meta-requirements", "Requirements", "of which Must"])
    for cat, items in groups.items():
        req = [r for r in items if not is_meta(r)]
        c = t.add_row().cells
        c[0].text, c[1].text, c[2].text = cat, str(sum(map(is_meta, items))), str(len(req))
        c[3].text = str(sum(r["priority"] == "Must" for r in req))
    req = concrete(rows)
    c = t.add_row().cells
    c[0].text, c[1].text, c[2].text = "Total", str(sum(map(is_meta, act))), str(len(req))
    c[3].text = str(sum(r["priority"] == "Must" for r in req))
    doc.add_paragraph(summary(rows))

    doc.add_heading("Structure", level=2)
    t = doc.add_table(rows=1, cols=2); t.style = "Table Grid"
    header(t, ["Meta-requirement", "Requirements"])
    for m in (r for r in act if is_meta(r)):
        c = t.add_row().cells
        c[0].paragraphs[0].add_run(f"{m['identifier']} {m['title']}").bold = True
        c[1].text = "\n".join(f"{k['identifier']} {k['title']}" for k in children(rows, m["identifier"]))

    for cat, items in groups.items():
        doc.add_heading(cat, level=2)
        t = doc.add_table(rows=1, cols=4); t.style = "Table Grid"
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        header(t, ["ID", "Requirement", "Prioritisation", "Status"])
        for r in items:
            c = t.add_row().cells
            c[0].text = r["identifier"]
            title = c[1].paragraphs[0].add_run(r["title"] + (" (meta-requirement)" if is_meta(r) else ""))
            title.bold = True
            c[1].add_paragraph(text_of(r))
            if r["possibleSolution"]:
                ps = c[1].add_paragraph()
                ps.add_run("Possible solution: ").bold = True
                ps.add_run(r["possibleSolution"])
            meta_line = (f"Type: {r['type'].lower()} · Role: {r['audience'].lower()} · "
                         f"Sources: {r['source'].replace(';', ',')}")
            if r["isPartOf"]:
                meta_line += f" · Part of: {r['isPartOf']}"
            if is_meta(r):
                meta_line += " · Sub-requirements: " + ", ".join(k["identifier"] for k in children(rows, r["identifier"]))
            c[1].add_paragraph().add_run(meta_line).italic = True
            c[2].text = r["priority"]
            c[3].text = status_label(r, rows)
            if is_meta(r):
                for cell in c:
                    shade(cell)
        for row in t.rows:
            for cell, width in zip(row.cells, [Cm(1.6), Cm(10.4), Cm(2.0), Cm(2.6)]):
                cell.width = width

    withdrawn = [r for r in rows if r["status"] == "Withdrawn"]
    if withdrawn:
        doc.add_heading("Withdrawn requirements", level=2)
        t = doc.add_table(rows=1, cols=3); t.style = "Table Grid"
        header(t, ["ID", "Title", "Reason"])
        for r in withdrawn:
            c = t.add_row().cells
            c[0].text, c[1].text = r["identifier"], r["title"]
            reason = r["rationale"].split("Withdrawn after", 1)
            c[2].text = ("Withdrawn after" + reason[1]) if len(reason) == 2 else r["rationale"]
    doc.save(path)
    print(f"wrote {path}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--docx", help="also write the catalogue tables to this Word file")
    args = ap.parse_args()
    rows, sources = load()
    build_md(rows, sources)
    build_jsonld(rows)
    if args.docx:
        build_docx(rows, args.docx)

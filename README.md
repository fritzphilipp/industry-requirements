# NFDI4Energy Industry Requirements

Living version of the requirements catalogue from NFDI4Energy Deliverable **D3.1.2.2 – Written, structured list of requirements** (Task Area 3, Measure 3.1): the requirements industry partners place on their participation in the NFDI4Energy research data infrastructure, in particular on data sharing with energy research.

**Website:** https://fritzphilipp.github.io/industry-requirements/

The repository is based on the [NFDI4Energy requirements template](https://github.com/NFDI4Energy/requirements_template), like the [metadata requirements](https://github.com/NFDI4Energy/metadata-requirements) (D4.3.1).

## Contents

| Path | Purpose |
|---|---|
| `requirements/requirements.csv` | **The catalogue: master copy.** One row per requirement. |
| `requirements/schema.json` | Field definitions: DCMI Metadata Terms plus catalogue extensions, mandatory fields, allowed values. |
| `requirements/sources.csv` | Source codes (WS-24, INT-01, …) used in the `source` column. |
| `CHANGELOG.md` | Changes to the catalogue, per version. |
| `docs/` | Website (MkDocs Material). `docs/content/catalogue.md` and `docs/data/` are generated, do not edit them. |
| `scripts/validate.py` | Checks IDs, allowed values and cross-references. Runs on every pull request and before each deployment. |
| `scripts/build_catalogue.py` | Generates the text view and the JSON-LD export (DCMI terms) of the catalogue; with `--docx` also the tables for the deliverable in Word. |
| `scripts/import_docx.py` | One-off import from the Word version of the deliverable (already done; produces the original column names of v1.0.0). |
| `.github/workflows/` | Deployment to GitHub Pages on push to `main`; validation on pull requests. |

## Contributing

See [Contribute](https://fritzphilipp.github.io/industry-requirements/content/contribute/) on the website: via e-mail, issue forms or pull request. Field definitions are on the [Schema](https://fritzphilipp.github.io/industry-requirements/content/schema/) page.

## Local preview

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-docs.txt
python scripts/validate.py
mkdocs serve          # http://127.0.0.1:8000
```

## Tables for the deliverable

```bash
python scripts/build_catalogue.py --docx catalogue_tables.docx
```

The Word file contains the overview table, the summary sentence with the counts and one table per category, in the layout of D3.1.2.2. Copy them into the deliverable template so that the text and the website show the same version.

## Releases and citation

Citable versions are created as GitHub releases (tag `vMAJOR.MINOR.PATCH`) and archived by Zenodo with a DOI. Metadata for Zenodo is in `.zenodo.json`, citation information in `CITATION.cff`.

- MAJOR: new deliverable version or change of the schema
- MINOR: requirements added or withdrawn
- PATCH: status updates and corrections

## Licence

Content is licensed under [CC BY 4.0](LICENSE).

## Funding

The work was funded by the German Research Foundation (DFG) – 501865131 within the German National Research Data Infrastructure (NFDI, www.nfdi.de).

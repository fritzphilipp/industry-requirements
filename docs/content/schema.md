# Requirement schema

Every requirement is one row in [`requirements/requirements.csv`](https://github.com/fritzphilipp/industry-requirements/blob/main/requirements/requirements.csv). The schema follows the [NFDI4Energy requirements template](https://github.com/NFDI4Energy/requirements_template) used for the metadata requirements (D4.3.1) and adds the fields used in D3.1.2.2. Multiple values in one field are separated by `; `. The check in `scripts/validate.py` enforces the rules below on every pull request.

| Field | Required | Description | Allowed values / example | Template / DC Terms |
|---|:-:|---|---|---|
| Identifier | x | Stable ID: category code and two-digit number. Never reused or renumbered. | `ACG-04` | template · dcterms:identifier |
| Title | x | Short name of the requirement. | Proposal-based access request workflow | template · dcterms:title |
| Description | x | The requirement as one sentence, phrased "NFDI4Energy shall …". | NFDI4Energy shall implement a proposal-based request process … | template · dcterms:description |
| Rationale | | Why the requirement exists; link to the empirical material. | | new |
| Category | x | Code and name of the category. | `LBA – Legal basis and agreements`, `CDR – …`, `ACG – …`, `DQD – …`, `FI – …`, `INM – …`, `UI – User interface` | replaces *Topic* |
| Req. Type | x | Kind of requirement. | `Functional`, `Non-functional` | template · dcterms:type |
| Role | x | Industrial role the requirement serves (D3.1.2.1). | `Data provider`, `Data user`, `Both roles` | new |
| Priority | x | MoSCoW priority (see below). | `Must`, `Should`, `Could`, `Won't (this phase)` | replaces *Benefit of Requirement* |
| Status | x | Overall implementation status (see below). | `Implemented`, `Implemented in parts`, `In development`, `Planned`, `Under discussion`, `Not covered`, `Withdrawn` | new |
| Status Scope | | Where the solution comes from. | `NFDI4Energy`, `NFDI`, `Other` | new |
| Addressing Services | | Services or resources addressing the requirement, each with its own status. | `LDM4Energy (planned); IAM4NFDI (planned)` | new |
| Sources | x | Codes of the sources the requirement was derived from; resolved in `requirements/sources.csv`. | `WS-24; INT-01; EW-25` | new |
| Related Requirements | | IDs of requirements this one refers to or depends on. | `LBA-02; LBA-04` | ≈ *Parent Requirement* · dcterms:requires |
| Possible Solution | | Suggested solution(s). | | template |
| Validation of Goal | | How to check that the requirement is met. | | template |
| Responsibility | | Task area / measure (and person) responsible. | `TA3 – Measure 3.1` | template · dcterms:contributor |
| Creator | (x) | Person (name or ORCID) who added the requirement. | | template · dcterms:creator |
| Origination Institute | (x) | Institute (name or ROR) of the creator. | | template |
| Date of Creation | (x) | Date the requirement was added, `YYYY-MM-DD`. | `2025-11-30` | template · dcterms:created |
| Last Modified | | Date of the last substantive change, `YYYY-MM-DD`. | | dcterms:modified |

(x) = recommended; an empty value produces a warning, not an error.

## Priority (MoSCoW)

| Priority | Reading |
|---|---|
| Must | Without this requirement, industrial data sharing at the intended scale does not work. Its absence blocks either the provider or the user. |
| Should | Substantially improves adoption or usability. Its absence is an obstacle, but not a disqualifying factor. |
| Could | Valuable and named by participants, but with a clearly lower expected effect relative to effort. |
| Won't (this phase) | Raised, but outside the scope of the current project phase. Kept so that the decision is documented. |

## Status

| Status | Meaning |
|---|---|
| Implemented | A solution which fulfils the requirement is available in the current NFDI service portfolio or from an external source. |
| Implemented in parts | Existing solutions cover only some aspects of the requirement. |
| In development | Work on a solution has started. |
| Planned | Agreed to implement a solution, but not started. |
| Under discussion | Being discussed with the responsible service; no decision taken. |
| Not covered | No work currently allocated. A statement about the present, not a decision against the requirement. |
| Withdrawn | No longer pursued (e.g. merged into another requirement). The row and its ID are kept; give the reason in *Rationale*. |

## Differences to the metadata requirements template

- Added: `Rationale`, `Category`, `Role`, `Priority`, `Status`, `Status Scope`, `Addressing Services`, `Sources`, `Related Requirements`, `Last Modified`.
- Replaced: `Topic` → `Category`, `Benefit of Requirement` → `Priority` (MoSCoW), `Parent Requirement` → `Related Requirements`.
- Removed: `Lifecycle`, `Linked Terms` and `External` (specific to metadata requirements).

# Requirement schema

The catalogue uses the **[DCMI Metadata Terms](https://www.dublincore.org/specifications/dublin-core/dcmi-terms/)** (Dublin Core) as its base schema. Each requirement is one record in [`requirements/requirements.csv`](https://github.com/fritzphilipp/industry-requirements/blob/main/requirements/requirements.csv); the column names are the names of the DCMI terms. Information that DCMI does not cover (priority, status, rationale, …) is added as clearly marked extensions. The machine-readable definition is [`requirements/schema.json`](https://github.com/fritzphilipp/industry-requirements/blob/main/requirements/schema.json); `scripts/validate.py` checks every change against it.

The catalogue is also available as [JSON-LD](../data/requirements.jsonld) with DCMI terms, so that it can be processed with standard Linked Data tools.

## Fields

**M** = mandatory, **R** = recommended (an empty value produces a warning), **O** = optional. Multiple values in one field are separated by `; `.

| Column | Label on the website | DCMI term / extension | Oblig. | Description | Allowed values / example |
|---|---|---|:-:|---|---|
| `identifier` | ID | [dcterms:identifier](https://www.dublincore.org/specifications/dublin-core/dcmi-terms/#identifier) | M | Unique, stable identifier: category code and two-digit number. Never reused or renumbered. Its HTTP URI is the requirement's anchor on the table page (see below). | `ACG-04` |
| `title` | Title | [dcterms:title](https://www.dublincore.org/specifications/dublin-core/dcmi-terms/#title) | M | Short name of the requirement: *what* is needed, not *how*. | Purpose-based access decisions |
| `description` | Requirement | [dcterms:description](https://www.dublincore.org/specifications/dublin-core/dcmi-terms/#description) | M | The requirement as one statement of the outcome that must be achieved or the problem that must be solved, without a solution. See [writing rules](#writing-rules). | Data providers shall be able to decide on access … |
| `rationale` | Rationale | extension | O | Why the requirement exists; link to the empirical material. | |
| `possibleSolution` | Possible solution | extension | O | How the requirement could be met (services, tools, templates, procedures). | Proposal-based request process … |
| `subject` | Category | [dcterms:subject](https://www.dublincore.org/specifications/dublin-core/dcmi-terms/#subject) | M | Category of the requirement. | `LBA – Legal basis and agreements`, `CDR – …`, `ACG – …`, `DQD – …`, `FI – …`, `INM – …`, `UI – User interface` |
| `level` | Level | extension | M | Level in the two-level structure (see below). | `Meta-requirement`, `Requirement` |
| `isPartOf` | Parent | [dcterms:isPartOf](https://www.dublincore.org/specifications/dublin-core/dcmi-terms/#isPartOf) | M¹ | The meta-requirement this requirement belongs to. May point to another category. | `INM-04` |
| `type` | Type | [dcterms:type](https://www.dublincore.org/specifications/dublin-core/dcmi-terms/#type) | M | Kind of requirement. | `Functional`, `Non-functional` |
| `audience` | Role | [dcterms:audience](https://www.dublincore.org/specifications/dublin-core/dcmi-terms/#audience) | M | Industrial role the requirement serves (D3.1.2.1). | `Data provider`, `Data user`, `Both roles` |
| `priority` | Priority | extension | M | MoSCoW priority (see below). | `Must`, `Should`, `Could`, `Won't (this phase)` |
| `status` | Status | extension | M² | Implementation status (see below). | `Implemented`, `Implemented in parts`, `In development`, `Planned`, `Under discussion`, `Not covered`, `Withdrawn` |
| `statusScope` | Status scope | extension | O | Where the solution comes from. | `NFDI4Energy`, `NFDI`, `Other` |
| `addressingServices` | Addressing services | extension | O | Services or resources addressing the requirement, each with its own status. | `LDM4Energy (planned); IAM4NFDI (planned)` |
| `source` | Sources | [dcterms:source](https://www.dublincore.org/specifications/dublin-core/dcmi-terms/#source) | M | Codes of the sources the requirement was derived from; resolved in `requirements/sources.csv`. | `WS-24; INT-01; EW-25` |
| `relation` | Related | [dcterms:relation](https://www.dublincore.org/specifications/dublin-core/dcmi-terms/#relation) | O | Other requirements this one refers to or depends on (besides the parent). | `LBA-02; LBA-05` |
| `isReplacedBy` | Replaced by | [dcterms:isReplacedBy](https://www.dublincore.org/specifications/dublin-core/dcmi-terms/#isReplacedBy) | O | For withdrawn requirements: the requirement that takes over its content. | `UI-05` |
| `validationOfGoal` | Validation of goal | extension | O | How to check that the requirement is met. | |
| `contributor` | Responsibility | [dcterms:contributor](https://www.dublincore.org/specifications/dublin-core/dcmi-terms/#contributor) | O | Task area / measure (and person) responsible. | `TA3 – Measure 3.1` |
| `creator` | Creator | [dcterms:creator](https://www.dublincore.org/specifications/dublin-core/dcmi-terms/#creator) | R | Person who added the requirement, preferably as ORCID URI. | `https://orcid.org/0000-…` |
| `creatorAffiliation` | Creator affiliation | extension | R | Institution of the creator, preferably as ROR URI. | `https://ror.org/04t3en479` |
| `created` | Created | [dcterms:created](https://www.dublincore.org/specifications/dublin-core/dcmi-terms/#created) | R | Date the requirement was added, ISO 8601. | `2025-11-30` |
| `modified` | Modified | [dcterms:modified](https://www.dublincore.org/specifications/dublin-core/dcmi-terms/#modified) | O | Date of the last substantive change, ISO 8601. | `2026-12-11` |

¹ Mandatory for active requirements; must be empty for meta-requirements.
² Mandatory for requirements; may be empty for meta-requirements, whose status is then derived from their sub-requirements (e.g. "3/6 implemented").

Extensions use the namespace `https://fritzphilipp.github.io/industry-requirements/content/schema/#` in the JSON-LD export.

### Identifiers as HTTP URIs

DCMI recommends identifiers from a formal identification system and persistent identifiers as HTTP URIs. Within the catalogue the short identifier (`ACG-04`) is used; in the JSON-LD export every requirement is identified by the HTTP URI of its anchor on the table page, e.g. `https://fritzphilipp.github.io/industry-requirements/content/requirements-table/#ACG-04`. Each released version of the whole catalogue additionally receives a DOI on Zenodo. <!-- TODO: after moving the repository to the NFDI4Energy organisation, consider a persistent base URI (e.g. w3id.org) for the requirement URIs. -->

### Metadata of the catalogue as a whole

Properties that are the same for all requirements are stated once for the catalogue (in `schema.json` and in the JSON-LD export) rather than repeated in every row:

| DCMI term | Value |
|---|---|
| dcterms:title | NFDI4Energy Industry Requirements |
| dcterms:publisher | NFDI4Energy |
| dcterms:language | `en` |
| dcterms:license | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| dcterms:isVersionOf | NFDI4Energy Deliverable D3.1.2.2 – Written, structured list of requirements |
| dcterms:hasPart | all requirements |
| dcterms:hasVersion | released versions on Zenodo (DOI) |

## Writing rules

A requirement states **what** has to be achieved or which problem has to be solved, not **how**. Solution ideas go into `possibleSolution`.

| | Example |
|---|---|
| Not a requirement (describes a solution) | *Templates for Data Usage Agreements:* NFDI4Energy shall provide ready-to-use, legally reviewed DUA templates … |
| Requirement | *Low transaction costs for data usage agreements:* NFDI4Energy shall enable companies and researchers to conclude a legally sound agreement on the use of shared data with an effort proportionate to the value of a single dataset … |
| Possible solution | Ready-to-use, legally reviewed DUA templates (Resource Collection); machine-readable usage policies (ODRL Builder). |

Further rules:

- Phrase the description as "*⟨stakeholder⟩* shall be able to …" or "NFDI4Energy shall enable …".
- Name a concrete service, product, standard or tool only in `possibleSolution` or `addressingServices`.
- Requirements for user interfaces state the service they refer to (e.g. "In the Confidential Data Sharing Service, …").

## Two-level structure

The requirements differ in their level of abstraction: some state a general goal, others a concrete, checkable outcome. The catalogue therefore distinguishes two levels:

| Level | Meaning | Example |
|---|---|---|
| Meta-requirement | A goal that industrial data sharing in NFDI4Energy has to fulfil. It is met through its sub-requirements. | INM-04 Purpose-bound sharing as an alternative to open publication |
| Requirement | A concrete requirement whose fulfilment can be checked. | ACG-04 Purpose-based access decisions |

Rules:

- Every active requirement has exactly one parent meta-requirement (`isPartOf`). A meta-requirement has no parent.
- The parent may belong to another category: the category describes the subject of a requirement, the parent the goal it serves (e.g. UI-01, a user interface requirement, serves the legal goal LBA-07).
- Meta-requirements keep the identifier scheme of their category. Identifiers are not renumbered when a requirement changes its level.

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
| Withdrawn | No longer pursued. The record and its identifier are kept; the reason is given in `rationale`, a successor in `isReplacedBy`. Withdrawn requirements are hidden in the table by default and listed separately in the text view. |

## Relation to the NFDI4Energy requirements template

The [requirements template](https://github.com/NFDI4Energy/requirements_template) used for the metadata requirements (D4.3.1) maps some of its columns to DC Terms. This catalogue uses the DCMI term names directly as column names:

| Template column | This catalogue |
|---|---|
| Identifier, Title, Description | `identifier`, `title`, `description` |
| Topic | `subject` |
| Req. Type | `type` |
| Parent Requirement | `isPartOf` (+ `level`) |
| Possible Solution, Validation of Goal | `possibleSolution`, `validationOfGoal` |
| Responsibility | `contributor` |
| Creator, Origination Institute, Date of Creation | `creator`, `creatorAffiliation`, `created` |
| Benefit of Requirement | `priority` (MoSCoW) |
| Lifecycle, Linked Terms, External | not used (specific to metadata requirements) |

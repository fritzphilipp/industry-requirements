# Changelog

Changes to the requirements catalogue. Versions follow `MAJOR.MINOR.PATCH` (see README).

## [1.1.0] – unreleased

Changes after the internal TA3 review of the catalogue (December 2026). Source code of the review: `REV-26`.

### Schema: DCMI Metadata Terms
- The catalogue schema is now based on the DCMI Metadata Terms (Dublin Core). Column names are the DCMI term names: `identifier`, `title`, `description`, `subject` (category), `isPartOf` (parent), `type`, `audience` (role), `source`, `relation`, `contributor`, `creator`, `created`, `modified`. Information not covered by DCMI is kept as extensions: `rationale`, `possibleSolution`, `level`, `priority`, `status`, `statusScope`, `addressingServices`, `validationOfGoal`, `creatorAffiliation`.
- New field `isReplacedBy` (dcterms:isReplacedBy) for withdrawn requirements: ACG-06 → UI-05, LBA-04 → LBA-07.
- Mandatory fields defined in the new `requirements/schema.json` and enforced by the validation; `isPartOf` is now mandatory for active requirements.
- Catalogue-level metadata (publisher, language, licence, version of) stated once in `schema.json`.
- New JSON-LD export (`data/requirements.jsonld`) with an HTTP URI for every requirement.

### Requirements describe what, not how
- All active entries except FI-01 and INM-06 (explicitly confirmed in the first review round) were reformulated on the requirement level: title and description now state the outcome to be achieved or the problem to be solved. Solution ideas contained in the former descriptions were moved to `possibleSolution`.
- New titles: LBA-01 Low transaction costs for data usage agreements; LBA-02 Informed licence choice; LBA-03 Protection of confidential information in preliminary discussions; LBA-05 Pre-publication clearance of legal questions; LBA-06 Visible peer practice; CDR-01 Transformation of sensitive data into a shareable form; CDR-02 Analysis without transferring the data; CDR-03 Disclosure control of analysis results; CDR-04 Shareable form of sensitive data; ACG-01 Verified organisational affiliation of company users; ACG-02 Single sign-on across NFDI services; ACG-03 Restricted access to visible datasets; ACG-04 Purpose-based access decisions; ACG-05 Cataloguing without handing over data or access decisions; DQD-01 Standardised minimum description of every dataset; DQD-02 Early detection of data quality problems; DQD-03 Assessable fitness for use; DQD-04 Independent quality assurance on request; DQD-05 Correctable data without invalidating earlier analyses; DQD-06 Usable documentation with little effort; FI-02 Usable formats without proprietary barriers; FI-03 Semantic comparability of data from different organisations; FI-04 Finding data across the repository landscape; FI-05 Integration of data into analysis pipelines and company systems; INM-01 Recognition for contributing organisations; INM-02 Access to analytical competence; INM-03 Evidence of successful collaborations; INM-04 Purpose-bound sharing as an alternative to open publication; UI-01 Guided contribution of data; UI-02 Low effort for metadata provision; UI-03 Access conditions known before requesting; UI-04 Offering data without publishing it; UI-05 Transparency of requests for users and providers; UI-06 Anonymisation without expert knowledge.
- Review notes removed from the rationale texts; they are documented in this changelog.

### Structure
- Two-level structure introduced: new columns `Level` (`Meta-requirement` / `Requirement`) and `Parent`.
- New meta-requirements (drafts): LBA-07 Legal certainty for industrial data sharing, CDR-04 Use of sensitive data without disclosing confidential content, ACG-07 Trusted identities for industry users, DQD-08 Usable and trustworthy shared data, FI-06 Findable and interoperable industrial data, INM-07 Incentives for industrial data sharing.
- Existing requirements turned into meta-requirements: CDR-02 (distributed analysis, parent of CDR-03) and INM-04 (conditional sharing, parent of ACG-03, ACG-04, ACG-05, UI-03, UI-04, UI-05). This also resolves the overlap between INM-04 and ACG-04: INM-04 states the principle, ACG-04 the concrete workflow.

### New
- UI-06 Guided anonymisation workflow (draft; UI requirement for a service other than the data marketplace).

### Changed
- LBA-03: scope narrowed to the exploratory phase before a DUA is concluded.
- LBA-05: renamed to "Pre-publication checklist for legal questions".
- CDR-03: service-side contribution clarified (guidance and checklists for output checking).
- DQD-02: reformulated from the provider's perspective; priority Should → Could.
- DQD-03: reformulated; priority Should → Could.
- DQD-04: defined as voluntary review; mandatory review is not intended.
- DQD-05: industry relevance clarified, role → both roles; priority Must → Should.
- DQD-06: reformulated from the provider's perspective (low-effort documentation, discussion function).
- INM-02: wording softened ("help companies find researchers" instead of "match companies").
- UI-01, UI-03, UI-04, UI-05: scope stated explicitly (Confidential Data Sharing Service).
- UI-05: extended by the provider-side overview of requests (merged from ACG-06); role → both roles.
- UI-01: reference to the withdrawn LBA-04 removed.

### Withdrawn
- ACG-06: merged into UI-05.
- DQD-07: not specific to industrial data sharing.
- INM-05: outside the scope of a publicly funded infrastructure (was Won't).
- LBA-04: too specific to be a requirement of its own; the idea is kept as a possible solution under LBA-07.

### Unchanged after review
- FI-01, INM-06 explicitly confirmed.

## [1.0.0] – 2026-12-11

- Initial import of the 38 requirements of Deliverable D3.1.2.2.

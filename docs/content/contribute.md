# Contribute

The catalogue is maintained openly. Industry partners, service providers and members of the consortium can propose new requirements or report changes.

## Without a GitHub account

Send your proposal or comment by e-mail to the maintainers <!-- TODO: add contact address -->. Please name the requirement ID if your comment refers to an existing requirement.

## Through an issue

- [Propose a new requirement](https://github.com/fritzphilipp/industry-requirements/issues/new?template=new_requirement.yml)
- [Report a change of status or other correction](https://github.com/fritzphilipp/industry-requirements/issues/new?template=change_requirement.yml)

The maintainers review the issue and transfer accepted proposals into the CSV.

## Through a pull request

1. Edit `requirements/requirements.csv` (in a spreadsheet program or text editor; keep UTF-8 and comma as separator).
2. For a new requirement, use the next free number in its category. Never reuse or renumber an existing ID; set `Status` to `Withdrawn` instead of deleting a row.
3. If you use a new source, add its code to `requirements/sources.csv`.
4. Run `python scripts/validate.py` locally (optional; the check also runs automatically on the pull request).
5. Open a pull request and describe the change.

## Releases

At milestones (e.g. a new version of the deliverable) the maintainers create a GitHub release. Zenodo archives each release with its own DOI, so the deliverable text can cite exactly the catalogue version it describes.

# Release documentation and changelog

GitHub Releases is the public index of Loop Skills versions. The changelog records
changes under development and the notes for each published version.
[GitHub Releases](https://github.com/JimmyDi/loop-skills/releases) · [Changelog](../CHANGELOG.md)

## Prepare a version

Review the catalog and Unreleased entries for the skills included in the release.
For each new or changed skill, verify that its bundled references resolve and run
its documented smoke check in Loop with synthetic inputs. Confirm that the catalog
lists any new prerequisites and that each bundle includes its applicable licenses.
[Catalog](../README.md#catalog) · [Contribution guide](../CONTRIBUTING.md)

Move the confirmed entries into a dated version section in the changelog and leave
a fresh Unreleased section at the top. Review the release notes alongside the
bundles and merge the release changes into main.

## Publication

Create a GitHub Release from the reviewed commit on main using a repository-wide
`vMAJOR.MINOR.PATCH` tag. Use the dated changelog entry for the release notes and
include any compatibility changes, new prerequisites, or upgrade steps. Follow
the contribution guide's publication review before uploading release material.
[Publication review](../CONTRIBUTING.md#pre-pr-publication-review)

## Install a published version

Open the source tree for the release tag on GitHub and copy the URL of the skill
folder containing `SKILL.md`. In Loop Web, open **Settings → Integrations → Skills**,
add the tagged folder URL, review the bundle, and choose an installation scope.
Set up dependencies as described in the skill's instructions.
[Loop compatibility](loop-compatibility.md)

## Verification

Check that the GitHub release points to the reviewed commit and that its notes
match the dated changelog section. Open the tagged folder URLs for the skills in
the release and confirm that Loop previews the expected bundles from those URLs.

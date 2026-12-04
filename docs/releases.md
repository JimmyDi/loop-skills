# Releases

See [GitHub Releases](https://github.com/JimmyDi/loop-skills/releases) for published versions and the [changelog](../CHANGELOG.md) for changes under development.

## Install a specific release

1. Open a release on GitHub and select its tag to browse the repository at that version.
2. Open the desired folder under `skills/` and copy its GitHub URL. The URL should point to the folder containing `SKILL.md` and include the release tag after `/tree/`.
3. In Loop Web, open **Settings → Integrations → Skills**, add the folder URL, review the bundle, and choose an installation scope. Install any dependencies listed in the skill's instructions separately.

## Publish a release

1. Review the [catalog](../README.md#catalog) and [Unreleased changes](../CHANGELOG.md#unreleased). For each new or changed skill, verify that its bundled references resolve and run its documented smoke check in Loop with synthetic inputs. Follow the [contribution guide](../CONTRIBUTING.md) for bundle and license requirements.
2. Choose a repository-wide version and record the confirmed changes in a dated changelog section for that version. Leave a fresh `Unreleased` section at the top. Merge the changes into `main`.
3. Create a GitHub release using a tag in the form `vMAJOR.MINOR.PATCH` on the reviewed commit. Summarize the changes and include any new dependencies, compatibility requirements, or upgrade steps in the release notes.
4. Check that the release links to the intended commit and that the tagged skill folder URLs open the expected bundles.

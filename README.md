# Loop Skills

Independently installable Agent Skills for [Loop](https://github.com/JimmyDi/loop).

## Catalog

- [Vocabulary Quiz](skills/vocabulary-quiz/SKILL.md) ([Apache 2.0](skills/vocabulary-quiz/LICENSE)) creates English fill-in-the-blank videos with a 3–2–1 countdown and an optional worksheet PDF. Rendering requires Media MCP 0.4.1 or later. Long waits for image and video jobs require Media MCP 0.5.0 or later and a compatible Loop timeout configuration. The skill includes preflight and authorized setup instructions for a local managed Media backend. Remote HTTP delivery requires a supported authenticated import, shared output, or an authorized download client.

## Install a skill

In Loop Web, open **Settings → Integrations → Skills** and add the GitHub folder URL of a published skill. For a local installation, select the folder containing its SKILL.md. Review the files, choose project or personal scope, then select the skill in chat.

See the [release guide](docs/releases.md#install-a-published-version) to install a specific published version.

## Add a skill

Copy the [authoring template](template/SKILL.md.template) to `skills/<name>/SKILL.md`. Bundle references, scripts, and assets as needed. Declare runtime dependencies inside the skill that uses them. See the [contribution guide](CONTRIBUTING.md) and [Loop compatibility notes](docs/loop-compatibility.md).

## License

Original repository material uses the [Apache License 2.0](LICENSE). Include applicable licenses in each published skill so they travel with folder installations.

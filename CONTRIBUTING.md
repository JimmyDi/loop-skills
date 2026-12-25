# Contributing

1. Choose a unique lowercase, hyphenated name. Copy the [template](template/SKILL.md.template) to `skills/<name>/SKILL.md` and set the YAML name to the folder name. Use the description to explain when to select the skill.
2. Describe the inputs, workflow, and expected result. Keep references and assets inside the skill folder. If the skill calls a script or service, document its setup, dependencies, and retry behavior.
3. For original material licensed under Apache 2.0, include a copy of the [license](LICENSE) in the skill. Verify redistribution rights and preserve notices for third-party material.
4. Import the folder in Loop and run the workflow with synthetic inputs. Check that relative resource links resolve and record which Loop interfaces you tested.
5. Add an entry to the [catalog](README.md#catalog) with the folder link, purpose, and prerequisites. Record user-visible changes in the [changelog](CHANGELOG.md).

When preparing a version of the repository, follow the [release documentation](docs/releases.md).

## Pre-PR publication review

Before pushing or opening a PR, review the complete outgoing change set against its target branch. Include file names and contents, new files intended for the PR, outgoing commits and messages, author and committer identities, added and deleted lines, PR title and description, and all intended attachments. Use a public handle and a GitHub noreply address for both Git identities.

Check for these five categories.

1. **Credentials.** API keys, passwords, private keys, tokens, cookies, connection strings, and signed URLs.
2. **Personal information.** Private contact details, names tied to private activity, addresses, precise locations, account identifiers, and personal or customer records.
3. **Private paths and infrastructure.** Machine-specific paths, internal hosts, private endpoints, private repository URLs, and deployment identifiers.
4. **Private working data.** Real prompts, conversations, task or session history, local configuration, logs, caches, and generated output.
5. **Hidden or embedded data.** Encoded values, source maps, metadata, watermarks, screenshots, recordings, documents, and archives.

Run the [automated check](#sensitive-data-check) and review any matches locally in context. Open intended images, video, audio, PDFs, archives, and other attachments locally to inspect both their visible or audible content and metadata where relevant. Check screenshots and rendered media for visible names, paths, and watermarks. The automation covers sensitive metadata in PNG, JPEG, and WebP files. Image text and other media contents require separate review. Uninspected outgoing material blocks publication.

If sensitive information is found, stop PR creation or updates and related pushes or uploads. Report only the category, a safe repository-relative location when available, and the blocked status. Omit matched values and redact any sensitive part of the location. Wait for explicit instructions before editing, redacting, deleting, or excluding affected content, rewriting commits, or rotating credentials. Recheck the authorized changes before resuming publication.

## Sensitive data check

To scan before uploading, install [Gitleaks 8.30.1](https://github.com/gitleaks/gitleaks/releases/tag/v8.30.1) and Python 3.10 or later, then enable the repository hook from the checkout root. Install [ExifTool](https://exiftool.org/) when pushing changes to PNG, JPEG, or WebP files. Check for an existing hook path first. If you already use custom hooks, call `.githooks/pre-push` with the original arguments and input from your current hook.

~~~bash
git config --get core.hooksPath
git config --local core.hooksPath .githooks
~~~

The hook scans commits introduced by each pushed ref. For new refs, it excludes commits already reachable from local tracking refs for the destination remote. Fetch the destination first to refresh those refs. The hook stops the push if the scanner fails to run. Both the hook and CI require GitHub noreply addresses for the Git author and committer.

Pull requests targeting main and pushes to main run the same read-only check on the outgoing commits. It scans added and removed patch lines, commit messages, author and committer identities, and changed filenames. Earlier commits in the range are included even if the final tree has removed the value. Public CI prints a pass or failure without matching text, paths or report artifacts.

Gitleaks supplies credential and private-key rules. The repository adds email addresses, user home paths and labelled phone numbers. GitHub noreply addresses and the reserved example.com, example.net and example.org email domains are permitted. The file check blocks selected local-only paths such as environment files, runtime data, personal watermark configuration, logs, database files and package archives. ExifTool checks changed PNG, JPEG and WebP files for GPS tags, identifying fields and email or home paths in embedded metadata. A missing ExifTool or unreadable image blocks that check. Review image content, free-form personal information, other binary formats and PR attachments separately. CI runs after upload; run the same check locally before pushing.

To run the same check manually, run from the repository root after committing:

~~~bash
git fetch origin main
bash .github/security/scan.sh "$(git rev-parse origin/main)..$(git rev-parse HEAD)"
~~~

If the check fails, follow the [publication review procedure](#pre-pr-publication-review). Review changes to the workflow, rules and scan script as part of PR review. See [Gitleaks configuration](https://github.com/gitleaks/gitleaks#configuration) and [GitHub Actions secure use](https://docs.github.com/en/actions/reference/security/secure-use).

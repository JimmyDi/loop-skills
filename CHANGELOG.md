# Changelog

## [Unreleased]

### Added

- Repository layout for independently installable Loop skills, an authoring template, and contribution and compatibility guides.
- Added a sensitive-data check for outgoing credentials, common personal identifiers and commit metadata.
- Added an opt-in pre-push hook that runs the shared sensitive-data check and verifies GitHub noreply addresses for outgoing commits.
- Check outgoing commits for local-only files and personal information in PNG, JPEG and WebP metadata.
- Add the standalone Vocabulary Quiz skill for countdown videos and companion PDFs through Media MCP, with readiness checks, async rendering, safe retries, optional watermarks, and capability-based file handoff.

### Changed

- Loop Skills and the standalone Vocabulary Quiz skill now ship with the Apache License 2.0.

- Vocabulary Quiz can wait for long Media renders in one tool call and resume with the same job ID if the wait expires. Older servers retain short waits or status checks.
- Vocabulary Quiz reports Media readiness during preflight and guides authorized local Python setup before retrying failed checks.

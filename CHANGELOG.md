# Changelog

## [Unreleased]

### Added

- Repository layout for independently installable Loop skills, an authoring template, and contribution and compatibility guides.
- Added a sensitive-data check for outgoing credentials, common personal identifiers and commit metadata.
- Added an opt-in pre-push hook that runs the shared sensitive-data check and verifies GitHub noreply addresses for outgoing commits.
- Check outgoing commits for local-only files and personal information in PNG, JPEG and WebP metadata.

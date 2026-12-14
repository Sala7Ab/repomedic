# Changelog

All notable changes to RepoMedic are documented here.

## [0.2.0] - 2026-12-14

### Added
- Local filesystem scan with text and JSON reports.
- Stable RM001-RM006 repository hygiene rules.
- Safe traversal defaults, symlink skipping, and structured scan warnings.
- CLI exit codes and report output path protection.
- Automated tests and GitHub Actions CI workflow.

### Security and scope
- Secret-like detection is filename-only; file contents are never read.
- No network calls, telemetry, or repository code execution are part of the core.

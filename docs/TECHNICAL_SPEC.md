# Technical specification

## Product scope

RepoMedic is a local-first repository hygiene CLI. The current alpha release performs filesystem metadata checks only. It is deliberately not a content scanner, malware detector, dependency auditor, or static analyzer.

## Architecture

- `core/scanner.py`: validates the root and walks directories iteratively.
- `checks/basic.py`: applies deterministic metadata/name checks.
- `models.py`: report and finding data structures.
- `reporters/`: text and JSON presentation (text rendering currently lives in the CLI).
- `cli.py`: argument validation, orchestration, output handling, and exit codes.

## Safety invariants

1. Never execute repository content.
2. Never open or upload repository file contents.
3. Never modify files under the scan root.
4. Never follow symlinks; reject a symlink scan root.
5. Exclude common dependency, cache, and build directories by default.
6. Keep network access out of the core package.
7. Refuse report destinations inside the scanned root.

## Rule contract

Every rule has a stable `RM###` identifier, severity, concise message, and remediation recommendation. Rule output uses repository-relative POSIX paths. RM005 matches a conservative filename list only; it does not claim that a matching file contains a secret.

## Exit codes

- `0`: completed without high/critical findings.
- `1`: completed with one or more high/critical findings.
- `2`: invalid scan root or report I/O failure.

## Future extension points

Git metadata checks, configurable rules, baselines, and optional hosted integrations may be considered later. Any network integration must remain opt-in and isolated from the local scanner. No such integration is part of the current release.

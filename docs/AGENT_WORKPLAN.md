# AI Agent Workplan

## Human owner
Controls product scope, repository permissions, merges, releases, and publication. Agents are contributors, not autonomous maintainers.

## Roles and ownership
- Lead Developer: task breakdown, interfaces, integration review; no merge/release.
- Scanner Agent: `src/repomedic/core/`; safe traversal and root validation.
- Rules Agent: `src/repomedic/checks/`; individual checks and rule tests.
- CLI/Reporting Agent: CLI and reporters; no network behavior.
- QA Agent: tests and CI; must not weaken assertions to get green builds.
- Security Reviewer: review traversal, symlinks, secret leakage, subprocesses, report paths, privacy.

## Sequence
Sprint 0: interfaces, scanner contract, traversal tests, security review.
Sprint 1: RM001-RM006 checks, fixture tests, integration review.
Sprint 2: text/JSON reports, CLI/exit-code tests, output path safety.
Sprint 3: cross-platform/package validation, threat-model review, release candidate.

## Task contract
Every agent task states goal, allowed files, forbidden files/actions, acceptance criteria, required tests, and expected report. Agents use separate feature branches and avoid overlapping file ownership.

## Stop conditions
Stop on unexpected working-tree changes, unclear scope, destructive operations, a need for network access, real credentials in fixtures, or any requirement to execute scanned code.

## Owner approval required
Public CLI/schema changes, new network behavior, telemetry, content-reading secret checks, Git configuration changes, merge to main, tags/releases, and PyPI publication.

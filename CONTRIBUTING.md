# Contributing

Thanks for considering a contribution.

## Before opening a pull request

1. Open an issue for substantial changes so scope and safety can be discussed.
2. Keep changes focused and preserve stable RM rule identifiers.
3. Add or update tests for behavior changes.
4. Run `python -m pip install -e ".[dev]"`, `pytest`, `ruff check .`, and `ruff format --check .`.
5. Update user-facing documentation when CLI behavior or rule behavior changes.

## Security and privacy requirements

- The core must remain local-first and read-only.
- Do not add network requests, telemetry, or uploads to the core.
- Do not execute scanned project code or hooks.
- Do not read file contents for secret detection without a separately reviewed design and explicit scope change.
- Never include real credentials or personal data in tests, fixtures, logs, or issues.
- Do not follow symlinks or write generated reports inside the scanned repository.

## Pull requests

Describe the problem, the approach, tests run, and any compatibility or security implications. Keep one logical change per pull request where practical.

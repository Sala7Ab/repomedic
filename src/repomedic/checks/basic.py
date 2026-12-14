"""Initial repository hygiene checks. File contents are never opened."""

from __future__ import annotations

from pathlib import Path

from repomedic.models import Finding

SECRET_LIKE_NAMES = frozenset(
    {
        ".env",
        ".env.local",
        ".env.production",
        "id_rsa",
        "id_ed25519",
        "credentials.json",
        "secrets.yml",
        "secrets.yaml",
        "service-account.json",
    }
)


def run_basic_checks(
    root: Path,
    files: list[Path],
    max_file_size_bytes: int,
    warnings: list[str] | None = None,
) -> list[Finding]:
    findings: list[Finding] = []
    try:
        root_names = {item.name.casefold() for item in root.iterdir()}
    except OSError as exc:
        raise OSError(f"Cannot inspect repository root: {exc}") from exc

    checks = [
        (
            "RM001",
            not any(name.startswith("readme") for name in root_names),
            "README not found",
            "low",
            "No common README file was found at the repository root.",
            "Add a README describing the project, setup, and usage.",
        ),
        (
            "RM002",
            not any(name in root_names for name in {"license", "license.md", "license.txt"}),
            "LICENSE not found",
            "medium",
            "No common LICENSE file was found at the repository root.",
            "Add a license that clearly states how the project may be used.",
        ),
        (
            "RM003",
            ".gitignore" not in root_names,
            ".gitignore not found",
            "low",
            "No .gitignore file was found at the repository root.",
            "Add ignore rules for generated files, local environments, and secrets.",
        ),
    ]
    for rule, missing, title, severity, message, recommendation in checks:
        if missing:
            findings.append(Finding(rule, title, severity, message, recommendation))

    for item in files:
        relative = item.relative_to(root).as_posix()
        if item.name.casefold() in SECRET_LIKE_NAMES:
            findings.append(
                Finding(
                    "RM005",
                    "Secret-like filename",
                    "high",
                    "A filename commonly associated with secrets was found; "
                    "contents were not read.",
                    "Check whether credentials are present and rotate any exposed secrets.",
                    relative,
                )
            )
        try:
            size = item.stat(follow_symlinks=False).st_size
        except OSError as exc:
            if warnings is not None:
                warnings.append(f"Cannot stat {relative}: {exc}")
            continue
        if size > max_file_size_bytes:
            findings.append(
                Finding(
                    "RM004",
                    "Large file candidate",
                    "medium",
                    f"File exceeds configured size threshold ({size} bytes).",
                    "Consider Git LFS or excluding generated/binary assets.",
                    relative,
                    {"size_bytes": size, "threshold_bytes": max_file_size_bytes},
                )
            )

    if not files:
        findings.append(
            Finding(
                "RM006",
                "No eligible files",
                "info",
                "No eligible regular files were found after exclusions.",
                "Confirm the scan path and exclusion settings.",
            )
        )
    return findings

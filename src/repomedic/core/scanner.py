"""Safe filesystem traversal for repository scans."""
from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

DEFAULT_EXCLUDES = frozenset(
    {
        ".git",
        ".hg",
        ".svn",
        ".venv",
        "venv",
        "env",
        "node_modules",
        "__pycache__",
        ".pytest_cache",
        ".mypy_cache",
        ".ruff_cache",
        ".tox",
        ".nox",
        "dist",
        "build",
        ".idea",
        ".vscode",
    }
)


def validate_root(path: Path) -> Path:
    expanded = path.expanduser()
    if expanded.is_symlink():
        raise ValueError(f"Scan root must not be a symbolic link: {path}")
    root = expanded.resolve(strict=True)
    if not root.is_dir():
        raise NotADirectoryError(f"Scan path is not a directory: {path}")
    return root


def iter_files(
    root: Path,
    extra_excludes: set[str] | None = None,
    warnings: list[str] | None = None,
) -> Iterator[Path]:
    """Yield regular files in stable order; never follow symlinks."""
    excluded = DEFAULT_EXCLUDES | frozenset(extra_excludes or ())
    stack = [root]
    while stack:
        current = stack.pop()
        try:
            entries = sorted(
                current.iterdir(), key=lambda item: item.name.casefold(), reverse=True
            )
        except OSError as exc:
            if warnings is not None:
                warnings.append(f"Cannot read directory {current.relative_to(root)}: {exc}")
            continue
        for entry in entries:
            if entry.name in excluded:
                continue
            try:
                if entry.is_symlink():
                    continue
                if entry.is_dir():
                    stack.append(entry)
                elif entry.is_file():
                    yield entry
            except OSError as exc:
                if warnings is not None:
                    warnings.append(f"Cannot inspect {entry.relative_to(root)}: {exc}")

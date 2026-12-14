from pathlib import Path

import pytest

from repomedic.core.scanner import iter_files, validate_root


def test_scanner_finds_nested_files_and_skips_excluded_dirs(tmp_path: Path) -> None:
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "main.py").write_text("pass", encoding="utf-8")
    (tmp_path / ".git").mkdir()
    (tmp_path / ".git" / "config").write_text("ignored", encoding="utf-8")
    assert [p.relative_to(tmp_path).as_posix() for p in iter_files(tmp_path)] == ["src/main.py"]


def test_scanner_skips_symlink_files(tmp_path: Path) -> None:
    target = tmp_path / "target.txt"
    target.write_text("safe", encoding="utf-8")
    link = tmp_path / "linked.txt"
    try:
        link.symlink_to(target)
    except (OSError, NotImplementedError):
        pytest.skip("Symlinks are unavailable on this platform")
    assert [p.name for p in iter_files(tmp_path)] == ["target.txt"]


def test_root_must_be_directory(tmp_path: Path) -> None:
    file_path = tmp_path / "file.txt"
    file_path.write_text("x", encoding="utf-8")
    with pytest.raises(NotADirectoryError):
        validate_root(file_path)


def test_root_symlink_is_rejected(tmp_path: Path) -> None:
    target = tmp_path / "target"
    target.mkdir()
    link = tmp_path / "link"
    try:
        link.symlink_to(target, target_is_directory=True)
    except (OSError, NotImplementedError):
        pytest.skip("Symlinks are unavailable on this platform")
    with pytest.raises(ValueError, match="symbolic link"):
        validate_root(link)


def test_scanner_honors_additional_exclusions(tmp_path: Path) -> None:
    (tmp_path / "src").mkdir()
    (tmp_path / "vendor").mkdir()
    (tmp_path / "src" / "main.py").write_text("pass", encoding="utf-8")
    (tmp_path / "vendor" / "dependency.py").write_text("pass", encoding="utf-8")
    files = list(iter_files(tmp_path, extra_excludes={"vendor"}))
    assert [path.relative_to(tmp_path).as_posix() for path in files] == ["src/main.py"]


def test_scanner_skips_symlink_directories(tmp_path: Path) -> None:
    target = tmp_path.parent / f"{tmp_path.name}-external-target"
    target.mkdir()
    (target / "secret.txt").write_text("not scanned", encoding="utf-8")
    link = tmp_path / "linked-dir"
    try:
        link.symlink_to(target, target_is_directory=True)
    except (OSError, NotImplementedError):
        pytest.skip("Directory symlinks are unavailable on this platform")
    assert list(iter_files(tmp_path)) == []


def test_scanner_returns_files_in_stable_order(tmp_path: Path) -> None:
    (tmp_path / "z.txt").write_text("z", encoding="utf-8")
    (tmp_path / "A.txt").write_text("a", encoding="utf-8")
    (tmp_path / "m.txt").write_text("m", encoding="utf-8")
    first = [path.name for path in iter_files(tmp_path)]
    second = [path.name for path in iter_files(tmp_path)]
    assert first == second
    assert set(first) == {"A.txt", "m.txt", "z.txt"}

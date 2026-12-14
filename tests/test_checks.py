from pathlib import Path

from repomedic.checks.basic import run_basic_checks


def test_missing_metadata_checks(tmp_path: Path) -> None:
    (tmp_path / "app.py").write_text("print('hello')", encoding="utf-8")
    ids = {f.rule_id for f in run_basic_checks(tmp_path, [tmp_path / "app.py"], 50)}
    assert {"RM001", "RM002", "RM003"}.issubset(ids)


def test_secret_filename_is_flagged_without_content_scan(tmp_path: Path) -> None:
    secret = tmp_path / ".env"
    secret.write_text("THIS_IS_NOT_READ", encoding="utf-8")
    findings = run_basic_checks(tmp_path, [secret], 50)
    match = next(f for f in findings if f.rule_id == "RM005")
    assert match.path == ".env"
    assert "not read" in match.message


def test_large_file_threshold(tmp_path: Path) -> None:
    large = tmp_path / "asset.bin"
    large.write_bytes(b"x" * 20)
    findings = run_basic_checks(tmp_path, [large], 10)
    match = next(f for f in findings if f.rule_id == "RM004")
    assert match.evidence["size_bytes"] == 20


def test_clean_root_has_no_missing_metadata_findings(tmp_path: Path) -> None:
    for name in ("README.md", "LICENSE", ".gitignore", "source.py"):
        (tmp_path / name).write_text("ok", encoding="utf-8")
    findings = run_basic_checks(tmp_path, list(tmp_path.iterdir()), 1024)
    assert not {"RM001", "RM002", "RM003"}.intersection(f.rule_id for f in findings)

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


def test_metadata_detection_is_case_insensitive(tmp_path: Path) -> None:
    for name in ("ReadMe.MD", "License.MD", ".GITIGNORE", "app.py"):
        (tmp_path / name).write_text("ok", encoding="utf-8")
    findings = run_basic_checks(tmp_path, list(tmp_path.iterdir()), 1024)
    assert not {"RM001", "RM002", "RM003"}.intersection(f.rule_id for f in findings)


def test_secret_filename_detection_is_case_insensitive(tmp_path: Path) -> None:
    secret = tmp_path / "CREDENTIALS.JSON"
    secret.write_text("placeholder", encoding="utf-8")
    findings = run_basic_checks(tmp_path, [secret], 1024)
    assert any(f.rule_id == "RM005" and f.path == "CREDENTIALS.JSON" for f in findings)


def test_empty_scan_reports_no_eligible_files(tmp_path: Path) -> None:
    findings = run_basic_checks(tmp_path, [], 1024)
    assert [finding.rule_id for finding in findings] == ["RM001", "RM002", "RM003", "RM006"]


def test_stat_errors_are_reported_as_warnings(tmp_path: Path, monkeypatch) -> None:
    blocked = tmp_path / "blocked.txt"
    blocked.write_text("placeholder", encoding="utf-8")
    original_stat = Path.stat

    def deny_stat(path: Path, *args, **kwargs):
        if path == blocked:
            raise PermissionError("access denied")
        return original_stat(path, *args, **kwargs)

    monkeypatch.setattr(Path, "stat", deny_stat)
    warnings: list[str] = []
    findings = run_basic_checks(tmp_path, [blocked], 1024, warnings)
    assert not any(f.rule_id == "RM004" for f in findings)
    assert any("Cannot stat blocked.txt" in warning for warning in warnings)

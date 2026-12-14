import json
from pathlib import Path

from typer.testing import CliRunner

from repomedic.cli import app

runner = CliRunner()


def test_cli_text_scan(tmp_path: Path) -> None:
    (tmp_path / "README.md").write_text("hello", encoding="utf-8")
    result = runner.invoke(app, ["scan", str(tmp_path)])
    assert result.exit_code == 0
    assert "Files scanned: 1" in result.stdout


def test_cli_json_output_file_is_valid(tmp_path: Path) -> None:
    target = tmp_path / "repo"
    target.mkdir()
    (target / "README.md").write_text("hello", encoding="utf-8")
    output = tmp_path / "report.json"
    result = runner.invoke(app, ["scan", str(target), "--format", "json", "--output", str(output)])
    assert result.exit_code == 0
    assert json.loads(output.read_text(encoding="utf-8"))["files_scanned"] == 1


def test_cli_refuses_report_inside_scanned_root(tmp_path: Path) -> None:
    result = runner.invoke(app, ["scan", str(tmp_path), "--output", str(tmp_path / "report.txt")])
    assert result.exit_code == 2
    assert "Refusing to write report" in result.stdout


def test_cli_returns_one_for_secret_like_name(tmp_path: Path) -> None:
    (tmp_path / ".env").write_text("dummy", encoding="utf-8")
    result = runner.invoke(app, ["scan", str(tmp_path)])
    assert result.exit_code == 1


def test_cli_json_stdout_is_valid_json(tmp_path: Path) -> None:
    (tmp_path / "README.md").write_text("hello", encoding="utf-8")
    result = runner.invoke(app, ["scan", str(tmp_path), "--format", "json"])
    assert result.exit_code == 0
    assert json.loads(result.stdout)["files_scanned"] == 1


def test_cli_rejects_unsupported_report_format(tmp_path: Path) -> None:
    result = runner.invoke(app, ["scan", str(tmp_path), "--format", "xml"])
    assert result.exit_code != 0
    assert "format must be 'text' or 'json'" in result.output


def test_cli_rejects_zero_file_size_limit(tmp_path: Path) -> None:
    result = runner.invoke(app, ["scan", str(tmp_path), "--max-file-size-mb", "0"])
    assert result.exit_code != 0

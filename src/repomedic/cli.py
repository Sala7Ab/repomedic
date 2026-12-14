"""Command-line interface for RepoMedic."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Annotated

import typer
from rich.console import Console
from rich.table import Table

from repomedic import __version__
from repomedic.checks.basic import run_basic_checks
from repomedic.core.scanner import iter_files, validate_root
from repomedic.models import ScanReport
from repomedic.reporters.json_report import render_json

app = typer.Typer(help="Local-first, read-only repository health checker.", no_args_is_help=True)
console = Console()


def render_text(report: ScanReport) -> str:
    output = Console(record=True, width=120, color_system=None)
    table = Table(title="RepoMedic findings")
    table.add_column("Rule", style="bold")
    table.add_column("Severity")
    table.add_column("Finding")
    table.add_column("Path")
    for finding in report.findings:
        table.add_row(finding.rule_id, finding.severity, finding.title, finding.path or "—")
    output.print(table)
    output.print(f"Files scanned: {report.files_scanned}")
    output.print(f"Findings: {len(report.findings)}")
    if report.warnings:
        output.print(f"Warnings: {len(report.warnings)}")
        for warning in report.warnings:
            output.print(f"[yellow]Warning:[/yellow] {warning}")
    return output.export_text()


@app.command()
def scan(
    path: Annotated[Path, typer.Argument(help="Repository directory to inspect.")] = Path("."),
    format: Annotated[str, typer.Option("--format", help="Report format: text or json.")] = "text",
    output: Annotated[
        Path | None,
        typer.Option("--output", "-o", help="Write report to a file outside the scanned tree."),
    ] = None,
    max_file_size_mb: Annotated[
        int, typer.Option("--max-file-size-mb", min=1, help="Flag files larger than this size.")
    ] = 50,
) -> None:
    """Inspect repository structure without modifying or executing project files."""
    if format not in {"text", "json"}:
        raise typer.BadParameter("format must be 'text' or 'json'")
    try:
        root = validate_root(path)
        warnings: list[str] = []
        files = list(iter_files(root, warnings=warnings))
        findings = run_basic_checks(root, files, max_file_size_mb * 1024 * 1024, warnings)
        report = ScanReport(
            version=__version__,
            root=root.name or str(root),
            files_scanned=len(files),
            findings=findings,
            warnings=warnings,
        )
    except (OSError, ValueError) as exc:
        console.print(f"[red]Scan failed:[/red] {exc}")
        raise typer.Exit(code=2) from exc

    rendered = render_json(report) if format == "json" else render_text(report)
    if output is not None:
        destination = output.expanduser().resolve()
        if destination == root or root in destination.parents:
            console.print("[red]Refusing to write report inside scanned repository.[/red]")
            raise typer.Exit(code=2)
        try:
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_text(rendered, encoding="utf-8")
        except OSError as exc:
            console.print(f"[red]Could not write report:[/red] {exc}")
            raise typer.Exit(code=2) from exc
        console.print(f"Report written to: {destination}")
    else:
        sys.stdout.write(rendered)

    if any(item.severity in {"high", "critical"} for item in findings):
        raise typer.Exit(code=1)


@app.command()
def version() -> None:
    """Show the installed RepoMedic version."""
    console.print(f"RepoMedic {__version__}")


if __name__ == "__main__":
    app()

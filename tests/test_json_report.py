import json

from repomedic.models import Finding, ScanReport
from repomedic.reporters.json_report import render_json


def test_json_report_is_machine_readable() -> None:
    report = ScanReport(
        version="0.2.0",
        root="sample",
        files_scanned=1,
        findings=[
            Finding(
                "RM005",
                "Secret-like filename",
                "high",
                "Found by name.",
                "Review it.",
                ".env",
            )
        ],
    )
    parsed = json.loads(render_json(report))
    assert parsed["tool"] == "RepoMedic"
    assert parsed["findings"][0]["rule_id"] == "RM005"
    assert parsed["summary"]["high"] == 1

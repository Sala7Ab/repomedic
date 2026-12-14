"""Small data models used by RepoMedic."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Literal

Severity = Literal["info", "low", "medium", "high", "critical"]


@dataclass(slots=True)
class Finding:
    rule_id: str
    title: str
    severity: Severity
    message: str
    recommendation: str
    path: str | None = None
    evidence: dict[str, str | int | float | bool | None] = field(default_factory=dict)

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(slots=True)
class ScanReport:
    version: str
    root: str
    files_scanned: int = 0
    findings: list[Finding] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    tool: str = "RepoMedic"

    def to_dict(self) -> dict[str, object]:
        summary = {
            level: sum(finding.severity == level for finding in self.findings)
            for level in ("critical", "high", "medium", "low", "info")
        }
        return {
            "tool": self.tool,
            "version": self.version,
            "root": self.root,
            "files_scanned": self.files_scanned,
            "findings": [item.to_dict() for item in self.findings],
            "warnings": self.warnings,
            "summary": summary,
        }

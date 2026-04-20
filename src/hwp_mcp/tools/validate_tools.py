from __future__ import annotations

from pathlib import Path

from hwpx.tools import validate_document
from hwpx.tools import validate_package as _validate_package

from ..models import (
    ValidateDocumentResult,
    ValidatePackageResult,
    ValidationIssueModel,
)


def _issue_dict(issue) -> dict:
    level = getattr(issue, "level", None)
    return {
        "severity": getattr(level, "value", str(level)) if level is not None else None,
        "message": getattr(issue, "message", str(issue)),
        "path": getattr(issue, "part_name", None),
        "location": _line_col(issue),
    }


def _line_col(issue) -> str | None:
    line = getattr(issue, "line", None)
    col = getattr(issue, "column", None)
    if line is None and col is None:
        return None
    return f"line {line}, col {col}"


def register(mcp) -> None:
    @mcp.tool()
    def validate_schema(path: str) -> ValidateDocumentResult:
        """Run the HWPX XSD schema validator on header.xml and section*.xml parts.

        Returns issues grouped by part. `ok` is True iff no issues were found.
        """
        resolved = Path(path).expanduser().resolve()
        report = validate_document(str(resolved))
        issues = [ValidationIssueModel(**_issue_dict(i)) for i in report.issues]
        return ValidateDocumentResult(
            path=str(resolved),
            ok=len(issues) == 0,
            validated_parts=list(report.validated_parts),
            issues=issues,
        )

    @mcp.tool()
    def validate_package(path: str) -> ValidatePackageResult:
        """Run the ZIP / OPC / manifest package validator against an HWPX file.

        Reports structural problems (missing manifest entries, broken
        relationships, etc.). Issues are split into errors and warnings by
        severity level.
        """
        resolved = Path(path).expanduser().resolve()
        report = _validate_package(str(resolved))
        errors = [ValidationIssueModel(**_issue_dict(i)) for i in report.errors]
        warnings = [ValidationIssueModel(**_issue_dict(i)) for i in report.warnings]
        all_issues = [ValidationIssueModel(**_issue_dict(i)) for i in report.issues]
        return ValidatePackageResult(
            path=str(resolved),
            ok=bool(report.ok),
            checked_parts=list(report.checked_parts),
            errors=errors,
            warnings=warnings,
            issues=all_issues,
        )

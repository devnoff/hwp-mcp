from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


class SessionInfo(BaseModel):
    doc_id: str
    source_path: str | None
    dirty: bool
    opened_at: str
    section_count: int
    paragraph_count: int


class SaveResult(BaseModel):
    doc_id: str
    saved_path: str


class CloseResult(BaseModel):
    doc_id: str
    was_dirty: bool


class SimpleOk(BaseModel):
    ok: bool = True
    detail: str | None = None


class ParagraphPreview(BaseModel):
    section_index: int
    paragraph_index: int
    text: str


class Outline(BaseModel):
    doc_id: str
    section_count: int
    paragraph_count: int
    paragraphs: list[ParagraphPreview]
    truncated: bool = False


class AddTableResult(BaseModel):
    doc_id: str
    table_index: int
    rows: int
    cols: int


class TableMapEntry(BaseModel):
    table_index: int
    paragraph_index: int
    rows: int
    cols: int
    header_text: str
    first_row_preview: list[str]
    is_empty: bool


class TableMap(BaseModel):
    doc_id: str
    tables: list[TableMapEntry]


class TableFillApplied(BaseModel):
    path: str
    cell_address: tuple[int, int] | None = None
    value: str


class TableFillFailed(BaseModel):
    path: str
    reason: str


class TableFillSummary(BaseModel):
    doc_id: str
    applied_count: int
    failed_count: int
    applied: list[TableFillApplied]
    failed: list[TableFillFailed]


class LabelMatch(BaseModel):
    table_index: int
    row: int
    col: int
    label_text: str
    target_row: int | None = None
    target_col: int | None = None
    target_text: str | None = None


class LabelSearchResult(BaseModel):
    doc_id: str
    count: int
    matches: list[LabelMatch]


class ReplaceResult(BaseModel):
    doc_id: str
    search: str
    replacement: str
    replaced_count: int


class RunHit(BaseModel):
    section_index: int
    paragraph_index: int
    text: str
    char_pr_id_ref: str | None = None
    bold: bool | None = None
    italic: bool | None = None
    underline: bool | None = None


class FindRunsResult(BaseModel):
    doc_id: str
    count: int
    runs: list[RunHit]
    truncated: bool = False


class ExportResult(BaseModel):
    doc_id: str
    format: Literal["text", "markdown", "html"]
    content: str


class ValidationIssueModel(BaseModel):
    severity: str | None = None
    message: str
    path: str | None = None
    location: str | None = None

    model_config = {"extra": "allow"}


class ValidateDocumentResult(BaseModel):
    path: str
    ok: bool
    validated_parts: list[str] = Field(default_factory=list)
    issues: list[ValidationIssueModel] = Field(default_factory=list)


class ValidatePackageResult(BaseModel):
    path: str
    ok: bool
    checked_parts: list[str] = Field(default_factory=list)
    errors: list[ValidationIssueModel] = Field(default_factory=list)
    warnings: list[ValidationIssueModel] = Field(default_factory=list)
    issues: list[ValidationIssueModel] = Field(default_factory=list)


class UnpackResultModel(BaseModel):
    source: str
    output_dir: str
    files: list[str]


class PackResultModel(BaseModel):
    input_dir: str
    output_path: str
    entry_count: int


class AnalyzeTemplateResult(BaseModel):
    source: str
    summary: dict[str, Any]

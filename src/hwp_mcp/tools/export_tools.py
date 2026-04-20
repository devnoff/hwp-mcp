from __future__ import annotations

from typing import Literal

from ..models import ExportResult
from ..session import registry


def register(mcp) -> None:
    @mcp.tool()
    def export_document(
        doc_id: str,
        format: Literal["text", "markdown", "html"] = "markdown",
    ) -> ExportResult:
        """Serialize the document to plain text, Markdown, or HTML.

        Use this to let the model read a document's contents without having
        to parse the raw XML. `markdown` round-trips most text plus tables.
        """
        session = registry.get(doc_id)
        if format == "text":
            content = session.doc.export_text()
        elif format == "markdown":
            content = session.doc.export_markdown()
        elif format == "html":
            content = session.doc.export_html()
        else:
            raise ValueError(f"Unsupported format: {format!r}")
        return ExportResult(doc_id=doc_id, format=format, content=content)

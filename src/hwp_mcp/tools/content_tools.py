from __future__ import annotations

from ..models import Outline, ParagraphPreview, SessionInfo, SimpleOk
from ..session import registry


def register(mcp) -> None:
    @mcp.tool()
    def add_paragraph(
        doc_id: str,
        text: str,
        section_index: int | None = None,
        style_id_ref: str | int | None = None,
        char_pr_id_ref: str | int | None = None,
    ) -> SimpleOk:
        """Append a paragraph to the given section (or the last section if omitted).

        `style_id_ref` and `char_pr_id_ref` let you reuse an existing paragraph
        style / character property defined in the document's headers.
        """
        session = registry.get(doc_id)
        session.doc.add_paragraph(
            text,
            section_index=section_index,
            style_id_ref=style_id_ref,
            char_pr_id_ref=char_pr_id_ref,
        )
        session.dirty = True
        return SimpleOk(detail=f"Paragraph added to section {section_index if section_index is not None else 'last'}")

    @mcp.tool()
    def remove_paragraph(
        doc_id: str,
        paragraph_index: int,
        section_index: int | None = None,
    ) -> SimpleOk:
        """Remove the paragraph at the given index. Each section must keep ≥1 paragraph."""
        session = registry.get(doc_id)
        session.doc.remove_paragraph(paragraph_index, section_index=section_index)
        session.dirty = True
        return SimpleOk(detail=f"Paragraph {paragraph_index} removed")

    @mcp.tool()
    def add_section(doc_id: str, after: int | None = None) -> SimpleOk:
        """Insert a new section. `after=None` appends; otherwise inserts after that index."""
        session = registry.get(doc_id)
        session.doc.add_section(after=after)
        session.dirty = True
        return SimpleOk(detail=f"Section added (after={after})")

    @mcp.tool()
    def remove_section(doc_id: str, section_index: int) -> SimpleOk:
        """Remove the section at the given index. Document must keep ≥1 section."""
        session = registry.get(doc_id)
        session.doc.remove_section(section_index)
        session.dirty = True
        return SimpleOk(detail=f"Section {section_index} removed")

    @mcp.tool()
    def get_outline(
        doc_id: str,
        include_text_preview: bool = True,
        preview_length: int = 80,
        limit: int = 200,
    ) -> Outline:
        """List every paragraph with its section/paragraph index and a short text preview.

        Use this for orientation before editing. `limit` caps the number of
        paragraphs returned (document order); the `truncated` flag indicates
        whether the tail was omitted.
        """
        session = registry.get(doc_id)
        paragraphs: list[ParagraphPreview] = []
        truncated = False
        for sec_idx, section in enumerate(session.doc.sections):
            for para_idx, para in enumerate(section.paragraphs):
                if len(paragraphs) >= limit:
                    truncated = True
                    break
                text = (para.text or "") if include_text_preview else ""
                if preview_length and len(text) > preview_length:
                    text = text[:preview_length] + "…"
                paragraphs.append(
                    ParagraphPreview(
                        section_index=sec_idx,
                        paragraph_index=para_idx,
                        text=text,
                    )
                )
            if truncated:
                break
        return Outline(
            doc_id=doc_id,
            section_count=len(session.doc.sections),
            paragraph_count=len(session.doc.paragraphs),
            paragraphs=paragraphs,
            truncated=truncated,
        )

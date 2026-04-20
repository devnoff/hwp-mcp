from __future__ import annotations

from typing import Literal

from ..models import SimpleOk
from ..session import registry


def register(mcp) -> None:
    @mcp.tool()
    def set_running_element(
        doc_id: str,
        kind: Literal["header", "footer"],
        text: str,
        section_index: int | None = None,
        page_type: Literal["BOTH", "ODD", "EVEN"] = "BOTH",
    ) -> SimpleOk:
        """Set header or footer text for a section.

        `page_type` controls which pages the element applies to: `BOTH` (default),
        `ODD`, or `EVEN`. The underlying library creates the running-element
        part and wires it into the manifest if one does not exist.
        """
        session = registry.get(doc_id)
        setter = (
            session.doc.set_header_text
            if kind == "header"
            else session.doc.set_footer_text
        )
        setter(text, section_index=section_index, page_type=page_type)
        session.dirty = True
        return SimpleOk(detail=f"{kind} set (page_type={page_type})")

    @mcp.tool()
    def remove_running_element(
        doc_id: str,
        kind: Literal["header", "footer"],
        section_index: int | None = None,
        page_type: Literal["BOTH", "ODD", "EVEN"] = "BOTH",
    ) -> SimpleOk:
        """Remove a header or footer from a section and clean up the manifest."""
        session = registry.get(doc_id)
        remover = (
            session.doc.remove_header
            if kind == "header"
            else session.doc.remove_footer
        )
        remover(section_index=section_index, page_type=page_type)
        session.dirty = True
        return SimpleOk(detail=f"{kind} removed (page_type={page_type})")

"""Runtime patches applied to python-hwpx to work around upstream bugs.

Each patch is scoped narrowly, documented with an upstream reference, and
idempotent (safe to call more than once).
"""

from __future__ import annotations

from hwpx.oxml import document as _hwpx_document


_PATCHED_FLAG = "_hwp_mcp_patched"


def _append_child(parent, tag, attrib=None):
    """Element-type-agnostic SubElement replacement.

    Uses the parent's own ``makeelement`` so the created child is the same
    element implementation (lxml vs stdlib) as the parent. This is the pattern
    already used by ``_append_child`` inside python-hwpx for newer code paths.
    """
    child = parent.makeelement(tag, attrib or {})
    parent.append(child)
    return child


def _patched_ensure_text_element(self):
    """Replacement for ``HwpxOxmlTableCell._ensure_text_element``.

    Upstream uses ``xml.etree.ElementTree.SubElement`` against cell elements
    that are parsed via ``lxml``, which raises TypeError when a cell has no
    pre-existing run (empty cells in form templates). We swap to
    ``parent.makeelement`` so both element backends work.

    Upstream: python-hwpx hwpx/oxml/document.py::HwpxOxmlTableCell
              ._ensure_text_element (as of the currently pinned version).
    """
    HP = _hwpx_document._HP
    clear_cache = _hwpx_document._clear_paragraph_layout_cache
    default_sublist_attrs = _hwpx_document._default_sublist_attributes
    default_para_attrs = _hwpx_document._default_cell_paragraph_attributes

    sublist = self.element.find(f"{HP}subList")
    if sublist is None:
        sublist = _append_child(self.element, f"{HP}subList", default_sublist_attrs())
    paragraph = sublist.find(f"{HP}p")
    if paragraph is None:
        paragraph = _append_child(sublist, f"{HP}p", default_para_attrs())
    clear_cache(paragraph)
    run = paragraph.find(f"{HP}run")
    if run is None:
        run = _append_child(paragraph, f"{HP}run", {"charPrIDRef": "0"})
    text = run.find(f"{HP}t")
    if text is None:
        text = _append_child(run, f"{HP}t")
    return text


def apply_patches() -> None:
    """Install all runtime patches. Idempotent."""
    cell_cls = _hwpx_document.HwpxOxmlTableCell
    if getattr(cell_cls, _PATCHED_FLAG, False):
        return
    cell_cls._ensure_text_element = _patched_ensure_text_element
    setattr(cell_cls, _PATCHED_FLAG, True)

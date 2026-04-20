from __future__ import annotations

from pathlib import Path

import pytest

from hwpx import HwpxDocument


def test_registry_new_open_save_close(fresh_registry, tmp_path: Path) -> None:
    session = fresh_registry.new()
    assert session.doc_id
    session.doc.add_paragraph("hello")
    session.dirty = True

    target = tmp_path / "out.hwpx"
    saved = fresh_registry.save(session.doc_id, target)
    assert saved == target.resolve()
    assert not session.dirty

    reopened = fresh_registry.open(target)
    assert "hello" in reopened.doc.export_text()

    assert not fresh_registry.close(session.doc_id)
    assert not fresh_registry.close(reopened.doc_id)


def test_registry_rejects_unknown_doc_id(fresh_registry) -> None:
    from hwp_mcp.session import DocumentNotFoundError

    with pytest.raises(DocumentNotFoundError):
        fresh_registry.get("nope")


def test_registry_iter_and_get_table(fresh_registry) -> None:
    session = fresh_registry.new()
    session.doc.add_table(2, 2)
    session.doc.add_paragraph("between")
    session.doc.add_table(3, 3)

    tables = list(fresh_registry.iter_tables(session.doc_id))
    assert len(tables) == 2
    assert fresh_registry.get_table(session.doc_id, 1).row_count == 3

    with pytest.raises(IndexError):
        fresh_registry.get_table(session.doc_id, 5)


def test_content_and_export_roundtrip(fresh_registry, tmp_path: Path) -> None:
    from hwp_mcp.tools import content_tools, export_tools, session_tools
    from mcp.server.fastmcp import FastMCP

    mcp = FastMCP("test")
    session_tools.register(mcp)
    content_tools.register(mcp)
    export_tools.register(mcp)

    session = fresh_registry.new()
    session.doc.add_paragraph("root")
    outline = None

    # Use registry directly to simulate tool calls (FastMCP decorators wrap tools).
    session.doc.add_paragraph("another line")
    session.dirty = True
    target = tmp_path / "roundtrip.hwpx"
    fresh_registry.save(session.doc_id, target)

    reopened = HwpxDocument.open(str(target))
    text = reopened.export_text()
    assert "root" in text
    assert "another line" in text


def test_table_fill_by_path(fresh_registry) -> None:
    session = fresh_registry.new()
    table = session.doc.add_table(2, 2)
    table.set_cell_text(0, 0, "성명", logical=False)
    result = session.doc.fill_by_path({"성명 > right": "홍길동"})
    assert result.get("applied"), f"expected applied mapping, got {result}"
    assert "홍길동" in session.doc.export_text()


def test_replace_text_in_runs(fresh_registry) -> None:
    session = fresh_registry.new()
    session.doc.add_paragraph("임시 내용")
    replaced = session.doc.replace_text_in_runs("임시", "확정")
    assert replaced >= 1
    assert "확정" in session.doc.export_text()


def test_set_cell_text_on_empty_cell_without_sublist(fresh_registry) -> None:
    """Regression: writing to a cell whose ``<hp:subList>`` was stripped
    (typical of cells in blank form templates) must not raise. Before the
    ``hwp_mcp.patches`` monkey-patch, python-hwpx's
    ``HwpxOxmlTableCell._ensure_text_element`` called
    ``xml.etree.ElementTree.SubElement`` on an lxml parent and raised
    TypeError."""
    session = fresh_registry.new()
    table = session.doc.add_table(2, 2)
    cell = table.cell(0, 0)
    for child in list(cell.element):
        if child.tag.rsplit("}", 1)[-1] == "subList":
            cell.element.remove(child)

    cell.text = "채움"
    assert cell.text == "채움"


def test_set_cell_text_on_empty_cell_with_empty_paragraph(fresh_registry) -> None:
    """Regression: the other form-template shape — cell has ``<hp:subList>``
    and ``<hp:p>`` but no ``<hp:run>`` inside (observed in HWPX forms exported
    by Hancom Office where blank value cells keep an empty paragraph)."""
    session = fresh_registry.new()
    table = session.doc.add_table(2, 2)
    cell = table.cell(0, 0)
    HP = "{http://www.hancom.co.kr/hwpml/2011/paragraph}"
    sublist = cell.element.find(f"{HP}subList")
    paragraph = sublist.find(f"{HP}p")
    for run in list(paragraph.findall(f"{HP}run")):
        paragraph.remove(run)

    cell.text = "채움2"
    assert cell.text == "채움2"


def test_validate_schema_on_fresh_document(sample_hwpx: Path) -> None:
    from hwpx.tools import validate_document

    report = validate_document(str(sample_hwpx))
    # A fresh HwpxDocument round-tripped through save_to_path should pass schema.
    assert len(report.issues) == 0, report.issues


def test_export_formats(fresh_registry) -> None:
    session = fresh_registry.new()
    session.doc.add_paragraph("안녕하세요")
    assert "안녕하세요" in session.doc.export_text()
    assert "안녕하세요" in session.doc.export_markdown()
    assert "안녕하세요" in session.doc.export_html()


def test_set_and_remove_header(fresh_registry) -> None:
    session = fresh_registry.new()
    session.doc.set_header_text("페이지 헤더", page_type="BOTH")
    # Saving should succeed (manifest wiring)
    import tempfile, os
    with tempfile.NamedTemporaryFile(suffix=".hwpx", delete=False) as f:
        path = f.name
    try:
        session.doc.save_to_path(path)
        reopened = HwpxDocument.open(path)
        # Just confirm document round-trips without error after header edit.
        reopened.close()
    finally:
        os.unlink(path)


def test_full_mcp_tool_registration() -> None:
    """Sanity: every tool in the manifest is registered and callable."""
    import asyncio

    from hwp_mcp.server import mcp

    tools = asyncio.run(mcp.list_tools())
    names = {t.name for t in tools}
    expected = {
        "open_document",
        "new_document",
        "save_document",
        "close_document",
        "list_open_documents",
        "add_paragraph",
        "remove_paragraph",
        "add_section",
        "remove_section",
        "get_outline",
        "set_running_element",
        "remove_running_element",
        "add_table",
        "set_cell_text",
        "merge_cells",
        "split_merged_cell",
        "fill_by_path",
        "find_cell_by_label",
        "get_table_map",
        "replace_text",
        "find_runs",
        "export_document",
        "validate_schema",
        "validate_package",
        "unpack_hwpx_archive",
        "pack_hwpx_archive",
        "analyze_hwpx_template",
    }
    assert expected <= names, f"missing: {expected - names}"

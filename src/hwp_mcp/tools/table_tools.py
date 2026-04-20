from __future__ import annotations

from ..models import (
    AddTableResult,
    LabelMatch,
    LabelSearchResult,
    SimpleOk,
    TableFillApplied,
    TableFillFailed,
    TableFillSummary,
    TableMap,
    TableMapEntry,
)
from ..session import registry


def register(mcp) -> None:
    @mcp.tool()
    def add_table(
        doc_id: str,
        rows: int,
        cols: int,
        section_index: int | None = None,
        width: int | None = None,
        height: int | None = None,
    ) -> AddTableResult:
        """Append a rows×cols table to a section and return its document-order index.

        The returned `table_index` is the 0-based position across all tables in
        the document (traversed section by section). Use it with the other
        table tools.
        """
        session = registry.get(doc_id)
        session.doc.add_table(
            rows,
            cols,
            section_index=section_index,
            width=width,
            height=height,
        )
        session.dirty = True
        new_index = sum(1 for _ in registry.iter_tables(doc_id)) - 1
        return AddTableResult(
            doc_id=doc_id, table_index=new_index, rows=rows, cols=cols
        )

    @mcp.tool()
    def set_cell_text(
        doc_id: str,
        table_index: int,
        row: int,
        col: int,
        text: str,
        logical: bool = False,
        split_merged: bool = False,
    ) -> SimpleOk:
        """Set a cell's text.

        `logical=True` uses logical grid coordinates (accounting for merged
        cells). `split_merged=True` allows writing to a merged cell by first
        splitting it.
        """
        session = registry.get(doc_id)
        table = registry.get_table(doc_id, table_index)
        table.set_cell_text(
            row, col, text, logical=logical, split_merged=split_merged
        )
        session.dirty = True
        return SimpleOk(detail=f"table[{table_index}][{row},{col}] = {text!r}")

    @mcp.tool()
    def merge_cells(
        doc_id: str,
        table_index: int,
        start_row: int,
        start_col: int,
        end_row: int,
        end_col: int,
    ) -> SimpleOk:
        """Merge a rectangular range of cells (inclusive) in a table."""
        session = registry.get(doc_id)
        table = registry.get_table(doc_id, table_index)
        table.merge_cells(start_row, start_col, end_row, end_col)
        session.dirty = True
        return SimpleOk(
            detail=f"merged table[{table_index}] ({start_row},{start_col})→({end_row},{end_col})"
        )

    @mcp.tool()
    def split_merged_cell(
        doc_id: str, table_index: int, row: int, col: int
    ) -> SimpleOk:
        """Undo a merge at the given top-left cell and redistribute width/height."""
        session = registry.get(doc_id)
        table = registry.get_table(doc_id, table_index)
        table.split_merged_cell(row, col)
        session.dirty = True
        return SimpleOk(detail=f"split merged cell at table[{table_index}][{row},{col}]")

    @mcp.tool()
    def fill_by_path(
        doc_id: str, mappings: dict[str, str]
    ) -> TableFillSummary:
        """Apply label-path fills in one pass.

        Keys use the `"Label > direction"` syntax (e.g., `"성명 > right": "홍길동"`,
        `"항목 > below": "값"`). Returns a summary of applied and failed mappings.
        """
        session = registry.get(doc_id)
        result = session.doc.fill_by_path(mappings)
        session.dirty = True
        applied = [
            TableFillApplied(
                path=item.get("path", ""),
                cell_address=tuple(item["cell_address"])
                if item.get("cell_address")
                else None,
                value=item.get("value", ""),
            )
            for item in result.get("applied", [])
        ]
        failed = [
            TableFillFailed(
                path=item.get("path", ""),
                reason=item.get("reason", "unknown"),
            )
            for item in result.get("failed", [])
        ]
        return TableFillSummary(
            doc_id=doc_id,
            applied_count=len(applied),
            failed_count=len(failed),
            applied=applied,
            failed=failed,
        )

    @mcp.tool()
    def find_cell_by_label(
        doc_id: str,
        label_text: str,
        direction: str = "right",
    ) -> LabelSearchResult:
        """Locate cells that match a label; optionally peek at the neighbor cell.

        `direction` is `"right"`, `"below"`, `"left"`, `"above"`, or `"self"`.
        """
        session = registry.get(doc_id)
        result = session.doc.find_cell_by_label(label_text, direction=direction)
        matches = [
            LabelMatch(
                table_index=m.get("table_index", -1),
                row=m.get("row", -1),
                col=m.get("col", -1),
                label_text=m.get("label_text", label_text),
                target_row=m.get("target_row"),
                target_col=m.get("target_col"),
                target_text=m.get("target_text"),
            )
            for m in result.get("matches", [])
        ]
        return LabelSearchResult(
            doc_id=doc_id, count=len(matches), matches=matches
        )

    @mcp.tool()
    def get_table_map(doc_id: str) -> TableMap:
        """Return metadata for every table in document order."""
        session = registry.get(doc_id)
        raw = session.doc.get_table_map()
        entries = [TableMapEntry(**e) for e in raw.get("tables", [])]
        return TableMap(doc_id=doc_id, tables=entries)

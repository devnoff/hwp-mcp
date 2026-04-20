from __future__ import annotations

from ..models import FindRunsResult, ReplaceResult, RunHit
from ..session import registry


def register(mcp) -> None:
    @mcp.tool()
    def replace_text(
        doc_id: str,
        search: str,
        replacement: str,
        text_color: str | None = None,
        underline_type: str | None = None,
        char_pr_id_ref: str | int | None = None,
        limit: int | None = None,
    ) -> ReplaceResult:
        """Replace text inside runs (optionally filtered by style).

        Filters (`text_color` like `"#FF0000"`, `underline_type` like `"SINGLE"`,
        `char_pr_id_ref`) restrict which runs are searched. `limit` caps the
        number of replacements.
        """
        session = registry.get(doc_id)
        count = session.doc.replace_text_in_runs(
            search,
            replacement,
            text_color=text_color,
            underline_type=underline_type,
            char_pr_id_ref=char_pr_id_ref,
            limit=limit,
        )
        if count:
            session.dirty = True
        return ReplaceResult(
            doc_id=doc_id,
            search=search,
            replacement=replacement,
            replaced_count=count,
        )

    @mcp.tool()
    def find_runs(
        doc_id: str,
        text_color: str | None = None,
        underline_type: str | None = None,
        char_pr_id_ref: str | int | None = None,
        limit: int = 100,
    ) -> FindRunsResult:
        """Find runs matching the given style filters. Returns text + locator per hit."""
        session = registry.get(doc_id)
        runs = session.doc.find_runs_by_style(
            text_color=text_color,
            underline_type=underline_type,
            char_pr_id_ref=char_pr_id_ref,
        )
        section_index_by_obj = {
            id(sec): i for i, sec in enumerate(session.doc.sections)
        }
        hits: list[RunHit] = []
        truncated = False
        for run in runs:
            if len(hits) >= limit:
                truncated = True
                break
            para = run.paragraph
            section = getattr(para, "section", None)
            sec_idx = section_index_by_obj.get(id(section), -1) if section else -1
            try:
                para_idx = section.paragraphs.index(para) if section else -1
            except ValueError:
                para_idx = -1
            hits.append(
                RunHit(
                    section_index=sec_idx,
                    paragraph_index=para_idx,
                    text=run.text or "",
                    char_pr_id_ref=str(run.char_pr_id_ref)
                    if run.char_pr_id_ref is not None
                    else None,
                    bold=bool(run.bold) if run.bold is not None else None,
                    italic=bool(run.italic) if run.italic is not None else None,
                    underline=bool(run.underline) if run.underline is not None else None,
                )
            )
        return FindRunsResult(
            doc_id=doc_id, count=len(hits), runs=hits, truncated=truncated
        )

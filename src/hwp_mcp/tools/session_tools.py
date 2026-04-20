from __future__ import annotations

from ..models import CloseResult, SaveResult, SessionInfo
from ..session import registry


def register(mcp) -> None:
    @mcp.tool()
    def open_document(path: str) -> SessionInfo:
        """Open an existing HWPX file and return a session handle.

        Call this before any edit/export tool. Store the returned `doc_id`
        and reuse it until you call `save_document` and/or `close_document`.
        """
        session = registry.open(path)
        return SessionInfo(**session.info())

    @mcp.tool()
    def new_document() -> SessionInfo:
        """Create a blank HWPX document in memory and return a session handle.

        The document lives only in memory until you call `save_document` with
        an explicit `path`.
        """
        session = registry.new()
        return SessionInfo(**session.info())

    @mcp.tool()
    def save_document(doc_id: str, path: str | None = None) -> SaveResult:
        """Persist a session to disk.

        If `path` is omitted, the session must have been opened from a file
        (overwrites the original). For `new_document` sessions, `path` is
        required.
        """
        saved = registry.save(doc_id, path)
        return SaveResult(doc_id=doc_id, saved_path=str(saved))

    @mcp.tool()
    def close_document(doc_id: str) -> CloseResult:
        """Release a session. Returns `was_dirty=True` if there were unsaved edits.

        Closing a dirty session discards in-memory changes without error; call
        `save_document` first if you want to keep them.
        """
        was_dirty = registry.close(doc_id)
        return CloseResult(doc_id=doc_id, was_dirty=was_dirty)

    @mcp.tool()
    def list_open_documents() -> list[SessionInfo]:
        """List all currently open document sessions."""
        return [SessionInfo(**info) for info in registry.list()]

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Iterator

from hwpx import HwpxDocument


@dataclass
class DocumentSession:
    doc_id: str
    doc: HwpxDocument
    source_path: Path | None = None
    dirty: bool = False
    opened_at: datetime = field(default_factory=datetime.now)

    def info(self) -> dict:
        return {
            "doc_id": self.doc_id,
            "source_path": str(self.source_path) if self.source_path else None,
            "dirty": self.dirty,
            "opened_at": self.opened_at.isoformat(timespec="seconds"),
            "section_count": len(self.doc.sections),
            "paragraph_count": len(self.doc.paragraphs),
        }


class DocumentNotFoundError(KeyError):
    def __init__(self, doc_id: str) -> None:
        super().__init__(
            f"Unknown doc_id: {doc_id!r}. Call open_document or new_document first."
        )


class DocumentRegistry:
    def __init__(self) -> None:
        self._sessions: dict[str, DocumentSession] = {}

    @staticmethod
    def _new_id() -> str:
        return uuid.uuid4().hex[:8]

    def open(self, path: str | Path) -> DocumentSession:
        resolved = Path(path).expanduser().resolve()
        if not resolved.is_file():
            raise FileNotFoundError(f"HWPX file not found: {resolved}")
        doc = HwpxDocument.open(str(resolved))
        session = DocumentSession(self._new_id(), doc, source_path=resolved)
        self._sessions[session.doc_id] = session
        return session

    def new(self) -> DocumentSession:
        doc = HwpxDocument.new()
        session = DocumentSession(self._new_id(), doc)
        self._sessions[session.doc_id] = session
        return session

    def get(self, doc_id: str) -> DocumentSession:
        try:
            return self._sessions[doc_id]
        except KeyError as exc:
            raise DocumentNotFoundError(doc_id) from exc

    def save(self, doc_id: str, path: str | Path | None = None) -> Path:
        session = self.get(doc_id)
        target = Path(path).expanduser().resolve() if path else session.source_path
        if target is None:
            raise ValueError(
                "No path provided and this document was created via new_document(). "
                "Pass an explicit path to save_document."
            )
        target.parent.mkdir(parents=True, exist_ok=True)
        session.doc.save_to_path(str(target))
        session.source_path = target
        session.dirty = False
        return target

    def close(self, doc_id: str) -> bool:
        session = self._sessions.pop(doc_id, None)
        if session is None:
            return False
        try:
            session.doc.close()
        except Exception:
            pass
        return session.dirty

    def list(self) -> list[dict]:
        return [s.info() for s in self._sessions.values()]

    def iter_tables(self, doc_id: str) -> Iterator:
        session = self.get(doc_id)
        for section in session.doc.sections:
            for para in section.paragraphs:
                for table in para.tables:
                    yield table

    def get_table(self, doc_id: str, table_index: int):
        for i, table in enumerate(self.iter_tables(doc_id)):
            if i == table_index:
                return table
        raise IndexError(
            f"table_index {table_index} is out of range for doc {doc_id}"
        )


registry = DocumentRegistry()

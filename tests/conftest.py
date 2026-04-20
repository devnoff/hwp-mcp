from __future__ import annotations

from pathlib import Path

import pytest

from hwp_mcp.session import DocumentRegistry, registry as _global_registry


@pytest.fixture
def fresh_registry(monkeypatch):
    """Give each test an isolated DocumentRegistry."""
    reg = DocumentRegistry()
    monkeypatch.setattr("hwp_mcp.session.registry", reg)
    monkeypatch.setattr("hwp_mcp.tools.session_tools.registry", reg)
    monkeypatch.setattr("hwp_mcp.tools.content_tools.registry", reg)
    monkeypatch.setattr("hwp_mcp.tools.running_tools.registry", reg)
    monkeypatch.setattr("hwp_mcp.tools.table_tools.registry", reg)
    monkeypatch.setattr("hwp_mcp.tools.text_tools.registry", reg)
    monkeypatch.setattr("hwp_mcp.tools.export_tools.registry", reg)
    yield reg


@pytest.fixture
def sample_hwpx(tmp_path: Path) -> Path:
    """Write a minimal HWPX file for tests that need a file on disk."""
    from hwpx import HwpxDocument

    path = tmp_path / "sample.hwpx"
    doc = HwpxDocument.new()
    doc.add_paragraph("첫 번째 문단")
    doc.add_paragraph("두 번째 문단")
    doc.save_to_path(str(path))
    doc.close()
    return path

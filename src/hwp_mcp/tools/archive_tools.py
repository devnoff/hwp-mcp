from __future__ import annotations

from dataclasses import asdict
from pathlib import Path

from hwpx.tools.archive_cli import pack_hwpx, unpack_hwpx
from hwpx.tools.template_analyzer import analyze_template

from ..models import AnalyzeTemplateResult, PackResultModel, UnpackResultModel


def register(mcp) -> None:
    @mcp.tool()
    def unpack_hwpx_archive(
        path: str, target_dir: str, overwrite: bool = False, pretty_xml: bool = False
    ) -> UnpackResultModel:
        """Extract an HWPX into a directory of XML parts.

        Useful when you need to hand-edit or diff raw XML before repacking.
        `pretty_xml=True` reformats each part for readability.
        """
        source = Path(path).expanduser().resolve()
        out_dir = Path(target_dir).expanduser().resolve()
        out_dir.mkdir(parents=True, exist_ok=True)
        result = unpack_hwpx(
            str(source), str(out_dir), overwrite=overwrite, pretty_xml=pretty_xml
        )
        files = [entry.path for entry in result.entries]
        return UnpackResultModel(
            source=str(source), output_dir=str(out_dir), files=files
        )

    @mcp.tool()
    def pack_hwpx_archive(
        source_dir: str, output_path: str, overwrite: bool = False
    ) -> PackResultModel:
        """Repack a directory of XML parts back into an HWPX file."""
        src = Path(source_dir).expanduser().resolve()
        out = Path(output_path).expanduser().resolve()
        out.parent.mkdir(parents=True, exist_ok=True)
        result = pack_hwpx(str(src), str(out), overwrite=overwrite)
        return PackResultModel(
            input_dir=str(src),
            output_path=str(result.output_path),
            entry_count=len(result.entries),
        )

    @mcp.tool()
    def analyze_hwpx_template(path: str) -> AnalyzeTemplateResult:
        """Summarize an HWPX template: manifest parts, headers, sections, metrics.

        Use when you need a bird's-eye view of an unfamiliar template before
        writing fill rules. Returns a nested JSON summary.
        """
        resolved = Path(path).expanduser().resolve()
        analysis = analyze_template(str(resolved))
        summary = asdict(analysis)
        return AnalyzeTemplateResult(source=str(resolved), summary=summary)

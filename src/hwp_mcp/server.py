from __future__ import annotations

import logging
import sys

from mcp.server.fastmcp import FastMCP

from .tools import register_all

logging.basicConfig(
    level=logging.INFO,
    stream=sys.stderr,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)

mcp = FastMCP(
    "hwp-mcp",
    instructions=(
        "MCP server for HWPX document control, backed by python-hwpx. "
        "Edit workflow: open_document or new_document → edit tools (use doc_id) "
        "→ save_document → close_document."
    ),
)

register_all(mcp)


def main() -> None:
    """Entry point registered in pyproject.toml as the `hwp-mcp` script."""
    mcp.run()


if __name__ == "__main__":
    main()

from . import (
    archive_tools,
    content_tools,
    export_tools,
    running_tools,
    session_tools,
    table_tools,
    text_tools,
    validate_tools,
)

__all__ = [
    "archive_tools",
    "content_tools",
    "export_tools",
    "running_tools",
    "session_tools",
    "table_tools",
    "text_tools",
    "validate_tools",
]


def register_all(mcp) -> None:
    session_tools.register(mcp)
    content_tools.register(mcp)
    running_tools.register(mcp)
    table_tools.register(mcp)
    text_tools.register(mcp)
    export_tools.register(mcp)
    validate_tools.register(mcp)
    archive_tools.register(mcp)

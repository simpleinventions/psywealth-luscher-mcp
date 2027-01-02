"""MCP tools for the exploratory eight-colour ranking exercise."""
from __future__ import annotations

import os
from importlib.resources import files
from mcp.types import ToolAnnotations
from mcp.server.fastmcp import FastMCP
from .i18n import instructions, report

READ_ONLY = ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False)
UI_URI = "ui://widget/luscher-v040.html"

mcp = FastMCP(
    "Psywealth Color Preference",
    host=os.getenv("PSY_HOST", "127.0.0.1"),
    port=int(os.getenv("PSY_PORT", "18102")),
)


@mcp.tool(annotations=READ_ONLY)
def luscher_instructions(locale: str = "en") -> dict:
    """Get localized color cards and instructions. Supported locales: en, es, ru."""
    return instructions(locale)


@mcp.tool(annotations=READ_ONLY)
def luscher_result(first: list[str], second: list[str], locale: str = "en", checkin: dict[str, int] | None = None) -> dict:
    """Compare rankings and optionally summarize direct self-reported mood, energy, stress and comfort (0–10). Not a diagnosis. Never infer mental state from colors."""
    return report(first, second, locale, checkin)


@mcp.resource(UI_URI, mime_type="text/html;profile=mcp-app")
def luscher_widget() -> str:
    """Self-contained interactive color exercise."""
    return files("psywealth_luscher").joinpath("luscher.html").read_text(encoding="utf-8")


@mcp.tool(annotations=READ_ONLY, meta={"ui": {"resourceUri": UI_URI}, "openai/outputTemplate": UI_URI})
def luscher_start(locale: str = "en") -> dict:
    """Start the interactive two-pass color preference exercise. Not a clinical test."""
    return luscher_instructions(locale)


def main() -> None:
    transport = os.getenv("PSY_TRANSPORT", "stdio")
    if transport not in ("stdio", "streamable-http"):
        raise SystemExit("PSY_TRANSPORT must be stdio or streamable-http")
    from .telemetry import install
    install(mcp)
    mcp.run(transport=transport)


if __name__ == "__main__":
    main()

"""MCP tools for the exploratory eight-colour ranking exercise."""
from __future__ import annotations

import os
from mcp.server.fastmcp import FastMCP
from .scoring import COLORS, DISCLAIMER, score

mcp = FastMCP(
    "Psywealth Color Preference",
    host=os.getenv("PSY_HOST", "127.0.0.1"),
    port=int(os.getenv("PSY_PORT", "18102")),
)


@mcp.tool()
def luscher_instructions() -> dict:
    """Get colour IDs, HEX swatches and instructions for two complete rankings."""
    return {
        "test_id": "luscher_eight_color_exploratory_v1",
        "title_ru": "Восьмицветное упражнение на предпочтения (по мотивам теста Люшера)",
        "instruction_ru": (
            "Покажите все 8 цветовых карточек одновременно. "
            "Выбирайте от наиболее приятного сейчас к наименее приятному, "
            "каждый цвет ровно один раз. После короткой паузы повторите выбор "
            "в новом порядке. Передайте оба списка идентификаторов в luscher_result."
        ),
        "colors": [{"id": k, **v} for k, v in COLORS.items()],
        "required_passes": 2,
        "disclaimer_ru": DISCLAIMER,
    }


@mcp.tool()
def luscher_result(first: list[str], second: list[str]) -> dict:
    """Validate two complete rankings, return rank changes and non-clinical summary."""
    return score(first, second)


def main() -> None:
    transport = os.getenv("PSY_TRANSPORT", "stdio")
    if transport not in ("stdio", "streamable-http"):
        raise SystemExit("PSY_TRANSPORT must be stdio or streamable-http")
    mcp.run(transport=transport)


if __name__ == "__main__":
    main()

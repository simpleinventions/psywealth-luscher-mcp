"""Deterministic rank comparison; NOT a clinical Lüscher interpretation."""
from __future__ import annotations

from typing import Any

COLORS = {
    "gray": {"name_ru": "Серый", "hex": "#808080"},
    "blue": {"name_ru": "Синий", "hex": "#1F4E79"},
    "green": {"name_ru": "Зелёный", "hex": "#237245"},
    "red": {"name_ru": "Красный", "hex": "#C62828"},
    "yellow": {"name_ru": "Жёлтый", "hex": "#F4D03F"},
    "violet": {"name_ru": "Фиолетовый", "hex": "#7D3C98"},
    "brown": {"name_ru": "Коричневый", "hex": "#795548"},
    "black": {"name_ru": "Чёрный", "hex": "#151515"},
}
EXPECTED = set(COLORS)
DISCLAIMER = (
    "Это описание выбора цветов, а не диагностика личности, психического "
    "состояния или заболевания. Валидность цветового теста Люшера "
    "для таких выводов недостаточно подтверждена."
)


def validate_order(order: list[str], field: str) -> None:
    if not isinstance(order, list) or len(order) != 8:
        raise ValueError(f"{field}: ожидается список из ровно 8 цветов")
    if any(not isinstance(color, str) for color in order):
        raise ValueError(f"{field}: идентификаторы должны быть строками")
    if set(order) != EXPECTED or len(set(order)) != 8:
        raise ValueError(f"{field}: каждый из 8 цветов должен встретиться ровно один раз")


def score(first: list[str], second: list[str]) -> dict[str, Any]:
    """Return transparent, reproducible descriptive statistics only."""
    validate_order(first, "first")
    validate_order(second, "second")
    ranks_a = {c: idx + 1 for idx, c in enumerate(first)}
    ranks_b = {c: idx + 1 for idx, c in enumerate(second)}
    changes = {c: ranks_a[c] - ranks_b[c] for c in COLORS}
    sum_squared = sum((ranks_a[c] - ranks_b[c]) ** 2 for c in COLORS)
    rho = 1 - (6 * sum_squared) / (8 * (8 * 8 - 1))
    return {
        "test_id": "luscher_eight_color_exploratory_v1",
        "method": "two_complete_rankings",
        "first": first.copy(),
        "second": second.copy(),
        "rank_changes": changes,
        "rank_change_definition": "positive means moved toward the beginning on pass 2",
        "spearman_rho_between_passes": round(rho, 4),
        "top_three_second": second[:3],
        "bottom_three_second": second[-3:],
        "summary_ru": (
            "Во втором выборе первые три цвета: "
            + ", ".join(COLORS[c]["name_ru"] for c in second[:3])
            + ". Последние три: "
            + ", ".join(COLORS[c]["name_ru"] for c in second[-3:])
            + ". Корреляция рангов между двумя проходами: "
            + f"{rho:.2f}. Этот показатель описывает совпадение порядков, "
            + "а не психологическое качество."
        ),
        "disclaimer_ru": DISCLAIMER,
        "clinical_interpretation": None,
    }

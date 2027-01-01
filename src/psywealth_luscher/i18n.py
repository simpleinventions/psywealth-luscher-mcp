"""Locale catalog and descriptive, non-clinical reporting."""
import json
from functools import lru_cache
from importlib.resources import files
from .scoring import COLORS, score
from .interpretation import interpret

SUPPORTED = ("en", "es", "ru")
FIELDS = ("mood", "energy", "stress", "comfort")

def normalize(locale: str = "en") -> str:
    code = locale.replace("_", "-").split("-")[0].lower()
    return code if code in SUPPORTED else "en"

@lru_cache(maxsize=3)
def catalog(locale: str) -> dict:
    return json.loads(files("psywealth_luscher").joinpath("locales", normalize(locale)+".json").read_text(encoding="utf-8"))

def instructions(locale: str = "en") -> dict:
    locale = normalize(locale)
    t = catalog(locale)
    return {
        "test_id": "luscher_eight_color_exploratory_v1",
        "locale": locale, "supported_locales": list(SUPPORTED),
        "title": t["title"], "instruction": t["instruction"],
        "disclaimer": t["disclaimer"], "required_passes": 2,
        "title_ru": catalog("ru")["title"],
        "instruction_ru": catalog("ru")["instruction"],
        "disclaimer_ru": catalog("ru")["disclaimer"],
        "colors": [{"id": c, **v, "name": t["names"][i]} for i, (c, v) in enumerate(COLORS.items())],
        "checkin_fields": [{"id": k, "label": t["ui"][k], "min": 0, "max": 10, "optional": True} for k in FIELDS],
        "ui": t["ui"],
    }

def report(first: list[str], second: list[str], locale: str = "en", checkin: dict[str, int] | None = None) -> dict:
    locale = normalize(locale)
    t = catalog(locale)
    try:
        r = score(first, second)
    except ValueError:
        raise ValueError(t["error_order"]) from None
    ratings = {} if checkin is None else checkin
    if not isinstance(ratings, dict) or any(k not in FIELDS or type(v) is not int or not 0 <= v <= 10 for k, v in ratings.items()):
        raise ValueError(t["error_checkin"])
    names = dict(zip(COLORS, t["names"]))
    assoc = dict(zip(COLORS, t["associations"]))
    top, bottom = second[:3], second[-3:]
    rho = r["spearman_rho_between_passes"]
    shifts = r["rank_changes"]
    magnitude = max(map(abs, shifts.values()))
    largest = [c for c in COLORS if magnitude and abs(shifts[c]) == magnitude]
    shared = [c for c in top if c in first[:3]]
    r.update({
        "locale": locale,
        "summary": t["summary"].format(top=", ".join(names[c] for c in top), bottom=", ".join(names[c] for c in bottom), rho=f"{rho:.2f}"),
        "disclaimer": t["disclaimer"],
        "consistency_explanation": t["agreement"],
        "preference_dynamics": t["same"] if not largest else t["dynamics"].format(changes=", ".join(f"{names[c]} ({shifts[c]:+d})" for c in largest), shared=", ".join(names[c] for c in shared) or t["none"]),
        "top_three_overlap": shared,
        "largest_rank_changes": [{"id": c, "name": names[c], "change": shifts[c]} for c in largest],
        "color_associations": [{"id": c, "name": names[c], "association": assoc[c]} for c in top],
        "association_note": t["association_note"],
        "reflection_questions": t["reflection"],
        "self_report": {"ratings": dict(ratings), "labels": {k: t["ui"][k] for k in ratings}, "note": t["self_note"]} if ratings else None,
    })
    r["reflection_report"] = interpret(r, ratings, names, t)
    return r

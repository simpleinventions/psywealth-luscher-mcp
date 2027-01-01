"""Deterministic reflection, not a psychological assessment."""
SOURCES = [
    {"title": "Universal Patterns in Color-Emotion Associations (2020)", "url": "https://doi.org/10.1177/0956797620948810"},
    {"title": "Examining the Lüscher Color Test (1994)", "url": "https://pubmed.ncbi.nlm.nih.gov/7870544/"},
    {"title": "Cross-cultural validity and reliability of the Lüscher Color Test (1979)", "url": "https://pubmed.ncbi.nlm.nih.gov/512812/"},
    {"title": "Is it possible to assess personality traits by means of Lüscher Test? (2019)", "url": "https://jpps.susu.ru/jpps/en/article/view/551"},
]

def interpret(result, ratings, names, catalog):
    """Use ranks for reflection prompts and direct ratings for reported feelings."""
    t = catalog["interpretation"]
    first, second = result["first"], result["second"]
    themes = []
    for pos, color in enumerate(second[:3], 1):
        title, description, question = t["themes"][color]
        themes.append({"id": color, "name": names[color], "rank": pos,
                       "title": title, "description": description, "question": question})
    changes = result["rank_changes"]
    moved = sorted((c for c in second if changes[c]), key=lambda c: -abs(changes[c]))
    dynamics = [
        t["movement"].format(color=names[c], first=first.index(c)+1, second=second.index(c)+1)
        for c in moved[:3]
    ] or [t["unchanged"]]
    state = []
    practices = []
    for key in ("mood", "energy", "stress", "comfort"):
        if key not in ratings:
            continue
        value = ratings[key]
        band = 0 if value <= 3 else 1 if value <= 6 else 2
        state.append({"id": key, "value": value,
                      "text": t["state"][key][band].format(value=value)})
        practices.append(t["practice"][key][band])
    return {
        "version": "1.0",
        "basis": t["basis"],
        "themes": themes,
        "combination": t["combination"].format(first=themes[0]["title"], second=themes[1]["title"]),
        "dynamics": dynamics,
        "state": state,
        "state_note": t["state_note"] if state else t["no_state"],
        "questions": [item["question"] for item in themes] + [t["change_question"]],
        "practices": list(dict.fromkeys(practices)) or [t["general_practice"]],
        "disclaimer": t["disclaimer"],
        "sources": [dict(s) for s in SOURCES],
    }

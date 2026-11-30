from __future__ import annotations


def estimate(info: dict) -> dict:
    """Typical serving from the KB; drinks are reported in ml, food in g."""
    grams = info["serving_g"]
    if info["group"] == "drink":
        return {
            "value": round(grams / info["density_g_ml"]),
            "unit": "ml",
            "method": "kb_baseline",
            "label": "estimate",
            "grams": grams,
        }
    return {
        "value": round(grams),
        "unit": "g",
        "method": "kb_baseline",
        "label": "estimate",
        "grams": grams,
    }

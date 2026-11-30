from __future__ import annotations


def _macros(info: dict, grams: float) -> dict:
    scale = grams / 100.0
    return {
        "kcal": round(info["kcal_100g"] * scale),
        "protein_g": round(info["protein_100g"] * scale, 1),
        "carb_g": round(info["carb_100g"] * scale, 1),
        "fat_g": round(info["fat_100g"] * scale, 1),
    }


def nutrition(info: dict, grams: float) -> dict:
    return {"total": _macros(info, grams), "per_100g": _macros(info, 100.0)}

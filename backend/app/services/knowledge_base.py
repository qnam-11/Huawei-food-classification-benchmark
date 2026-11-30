from __future__ import annotations

import csv
import math
from pathlib import Path

PER_100G_KEYS = ("kcal_100g", "protein_100g", "carb_100g", "fat_100g")


class KnowledgeBase:
    def __init__(self, path: Path):
        with path.open(encoding="utf-8-sig", newline="") as fh:
            rows = list(csv.DictReader(fh))
        self._rows: dict[str, dict[str, str]] = {}
        self._info: dict[str, dict] = {}
        for row in rows:
            slug = row["slug"].strip()
            if slug in self._rows:
                raise ValueError(f"duplicate slug in {path}: {slug}")
            self._rows[slug] = row
            self._info[slug] = self._parse(path, slug, row)

    @staticmethod
    def _parse(path: Path, slug: str, row: dict[str, str]) -> dict:
        values = {key: row.get(key, "").strip() for key in PER_100G_KEYS}
        serving = row.get("serving_g", "").strip()
        verified = row.get("verified", "").strip().lower() == "true"
        if not verified or not serving or any(not value for value in values.values()):
            return {"slug": slug, "verified": False}
        try:
            parsed = {key: float(value) for key, value in values.items()}
            parsed["serving_g"] = float(serving)
            parsed["density_g_ml"] = float(row.get("density_g_ml") or 1.0)
        except ValueError as exc:
            raise ValueError(f"{path}: {slug}: {exc}") from exc
        if not all(math.isfinite(value) for value in parsed.values()):
            raise ValueError(f"{path}: {slug}: macros must be finite numbers")
        return {
            "slug": slug,
            "name_vi": row["name_vi"],
            "name_en": row["name_en"],
            "group": row.get("group", "").strip(),
            **parsed,
            "verified": True,
            "source": row.get("nutrition_source", "").strip(),
        }

    @property
    def verified_slugs(self) -> set[str]:
        return {slug for slug, info in self._info.items() if info["verified"]}

    def info(self, slug: str) -> dict | None:
        info = self._info.get(slug)
        return info if info and info["verified"] else None

    def name(self, slug: str) -> tuple[str, str]:
        row = self._rows.get(slug)
        if row is None:
            return slug, slug
        return row["name_vi"], row["name_en"]

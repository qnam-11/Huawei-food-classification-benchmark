from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class Prediction(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    slug: str = Field(alias="class")
    name_vi: str
    name_en: str
    confidence: float


class Macros(BaseModel):
    kcal: int
    protein_g: float
    carb_g: float
    fat_g: float


class Nutrition(BaseModel):
    total: Macros
    per_100g: Macros


class Volume(BaseModel):
    value: int
    unit: Literal["g", "ml"]
    method: Literal["kb_baseline"]
    label: Literal["estimate"]


class AnalyzeResponse(BaseModel):
    unknown: bool
    prediction: Prediction | None = None
    volume: Volume | None = None
    nutrition: Nutrition | None = None
    kb_verified: bool
    message: dict[str, str] | None = None


class HealthResponse(BaseModel):
    status: str
    device: str
    classes: int

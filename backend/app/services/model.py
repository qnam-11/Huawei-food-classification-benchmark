from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import timm
import torch

from app.services.preprocess import build_transform


@dataclass
class LoadedModel:
    model: torch.nn.Module
    transform: object
    classes: list[str]
    backbone: str
    img: int


def load_model(path: Path, device: str) -> LoadedModel:
    ckpt = torch.load(path, map_location="cpu", weights_only=True)
    classes = list(ckpt["classes"])
    backbone = ckpt["backbone"]
    img = int(ckpt.get("img", 224))
    model = timm.create_model(backbone, pretrained=False, num_classes=len(classes))
    model.load_state_dict(ckpt["state"])
    model.eval()
    model.to(device)
    cfg = model.pretrained_cfg
    return LoadedModel(
        model=model,
        transform=build_transform(img, cfg["mean"], cfg["std"]),
        classes=classes,
        backbone=backbone,
        img=img,
    )

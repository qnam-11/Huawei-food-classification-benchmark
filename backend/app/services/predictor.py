# from __future__ import annotations

# from dataclasses import dataclass

# import torch

# from app.services.model import LoadedModel


# @dataclass
# class Prediction:
#     slug: str
#     confidence: float


# def predict(loaded: LoadedModel, image, threshold: float) -> Prediction | None:
#     device = next(loaded.model.parameters()).device
#     x = loaded.transform(image).unsqueeze(0).to(device)
#     with torch.inference_mode():
#         probs = loaded.model(x).float().softmax(1)[0].cpu()

#     confidence = float(probs.max())
#     if confidence < threshold:
#         return None
#     return Prediction(slug=loaded.classes[int(probs.argmax())], confidence=confidence)

from __future__ import annotations

from dataclasses import dataclass

import torch

from app.services.model import LoadedModel


@dataclass
class Prediction:
    slug: str
    confidence: float


def predict(loaded: LoadedModel, image, threshold: float) -> Prediction | None:
    device = next(loaded.model.parameters()).device
    x = loaded.transform(image).unsqueeze(0).to(device)
    with torch.inference_mode():
        probs = loaded.model(x).float().softmax(1)[0].cpu()

    # --- DEBUG LOG BEFORE THRESHOLD ---
    top_k = min(3, len(loaded.classes))
    top_probs, top_idxs = torch.topk(probs, top_k)
    top_preds = [
        f"{loaded.classes[int(idx)]}: {float(prob):.4f} ({float(prob)*100:.2f}%)"
        for prob, idx in zip(top_probs, top_idxs)
    ]
    print(f"\n[MODEL RAW RESPONSE] Threshold: {threshold} | Top-{top_k}: {' | '.join(top_preds)}", flush=True)
    # ----------------------------------

    confidence = float(probs.max())
    if confidence < threshold:
        return None
    return Prediction(slug=loaded.classes[int(probs.argmax())], confidence=confidence)
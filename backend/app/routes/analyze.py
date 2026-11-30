import logging
import time

from fastapi import APIRouter, File, Request, UploadFile

from app.config import settings
from app.schemas import AnalyzeResponse, Macros, Nutrition, Prediction, Volume
from app.services.nutrition import nutrition
from app.services.predictor import predict as run_predict
from app.services.preprocess import load_image
from app.services.volume import estimate
from app.utils.errors import (
    AppError,
    FileTooLargeError,
    InferenceFailedError,
    UnsupportedTypeError,
)

router = APIRouter(prefix="/api", tags=["analyze"])

logger = logging.getLogger("food_web")

ALLOWED_TYPES = {"image/jpeg", "image/png", "image/webp"}

UNKNOWN_MESSAGE = {
    "en": "The model cannot recognize the food, please upload another picture.",
    "vi": "Mô hình không nhận diện được món ăn, vui lòng tải lên ảnh khác.",
}


@router.post("/analyze", response_model=AnalyzeResponse, response_model_exclude_none=True)
async def analyze(
    request: Request,
    file: UploadFile = File(...),
) -> AnalyzeResponse:
    if file.content_type not in ALLOWED_TYPES:
        raise UnsupportedTypeError(file.content_type)

    try:
        chunks: list[bytes] = []
        size = 0
        while chunk := await file.read(1024 * 1024):
            size += len(chunk)
            if size > settings.max_upload_bytes:
                raise FileTooLargeError(f"{size}+ bytes")
            chunks.append(chunk)
        if not chunks:
            raise UnsupportedTypeError("empty upload")
        data = b"".join(chunks)

        started = time.perf_counter()
        image = load_image(data)
        result = run_predict(request.app.state.model, image, settings.unknown_threshold)
    except AppError:
        raise
    except Exception as exc:
        logger.exception("inference failed")
        raise InferenceFailedError() from exc

    if result is None:
        logger.warning("unrecognized: The model cannot recognize the food, please upload another picture.")
        return AnalyzeResponse(unknown=True, kb_verified=False, message=UNKNOWN_MESSAGE)

    info = request.app.state.kb.info(result.slug)
    volume = estimate(info)
    block = nutrition(info, volume["grams"])
    logger.info("analyzed %s in %.0f ms", result.slug, (time.perf_counter() - started) * 1000)
    return AnalyzeResponse(
        unknown=False,
        prediction=Prediction(
            slug=result.slug,
            name_vi=info["name_vi"],
            name_en=info["name_en"],
            confidence=result.confidence,
        ),
        volume=Volume(
            value=volume["value"],
            unit=volume["unit"],
            method=volume["method"],
            label=volume["label"],
        ),
        nutrition=Nutrition(
            total=Macros(**block["total"]),
            per_100g=Macros(**block["per_100g"]),
        ),
        kb_verified=info["verified"],
    )

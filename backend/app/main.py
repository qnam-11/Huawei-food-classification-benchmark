import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import settings
from app.routes import analyze, health
from app.services.knowledge_base import KnowledgeBase
from app.services.model import load_model
from app.utils.errors import AppError
from app.utils.upload_limit import UploadLimitMiddleware

logger = logging.getLogger("food_web")


@asynccontextmanager
async def lifespan(app: FastAPI):
    if not settings.model_file.exists():
        raise RuntimeError(f"checkpoint not found: {settings.model_file}")
    if not settings.kb_file.exists():
        raise RuntimeError(f"nutrition CSV not found: {settings.kb_file}")

    kb = KnowledgeBase(settings.kb_file)
    loaded = load_model(settings.model_file, settings.torch_device())
    missing = sorted(set(loaded.classes) - kb.verified_slugs)
    if missing:
        raise RuntimeError(
            f"classes without a verified knowledge-base row: {missing}"
        )

    app.state.kb = kb
    app.state.model = loaded
    logger.info(
        "device=%s backbone=%s classes=%d",
        settings.torch_device(),
        loaded.backbone,
        len(loaded.classes),
    )
    yield


app = FastAPI(title="Vietnamese Food Recognition API", lifespan=lifespan)

app.add_middleware(UploadLimitMiddleware, max_bytes=settings.max_upload_bytes)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.origins,
    # Dev servers move between localhost and LAN IPs; allow the private ranges.
    allow_origin_regex=(
        r"http://(localhost|127\.0\.0\.1"
        r"|10\.\d{1,3}\.\d{1,3}\.\d{1,3}"
        r"|192\.168\.\d{1,3}\.\d{1,3}"
        r"|169\.254\.\d{1,3}\.\d{1,3}"
        r"|172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3})(?::\d+)?"
    ),
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(analyze.router)


@app.exception_handler(AppError)
async def app_error_handler(request: Request, exc: AppError) -> JSONResponse:
    logger.warning("%s: %s", exc.code, exc.detail)
    # detail stays in the server log; clients only get the code they translate
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": {"code": exc.code}},
    )

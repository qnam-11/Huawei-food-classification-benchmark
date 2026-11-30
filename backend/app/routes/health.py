from fastapi import APIRouter, Request

from app.schemas import HealthResponse

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
def health(request: Request) -> HealthResponse:
    loaded = request.app.state.model
    return HealthResponse(
        status="ok", device=str(next(loaded.model.parameters()).device), classes=len(loaded.classes)
    )

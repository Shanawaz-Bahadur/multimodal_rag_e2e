from fastapi import APIRouter
from api.schemas import HealthResponse

router = APIRouter(tags=["Health"])

@router.get("/health/live", response_model=HealthResponse)
def liveness():
    return HealthResponse(status="ok", service="multimodal-rag-api")

@router.get("/health/ready", response_model=HealthResponse)
def readiness():
    # Process-level readiness only; dependency checks come in a later phase.
    return HealthResponse(status="ready", service="multimodal-rag-api")

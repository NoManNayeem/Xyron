"""
Health check and system status endpoints.
"""

from fastapi import APIRouter
from app.models import HealthResponse
from datetime import datetime

router = APIRouter(prefix="/health", tags=["Health"])


@router.get("/", response_model=HealthResponse)
async def health_check():
    """
    Health check endpoint.
    """
    return HealthResponse(
        status="healthy",
        version="1.0.0",
        timestamp=datetime.now()
    )

"""
Dataset management API endpoints.
"""

from fastapi import APIRouter, HTTPException
from app.models import CreateDatasetRequest, DatasetResponse
from cognee.modules.data.methods import create_authorized_dataset
from cognee.modules.users.methods import create_user
from config import configure_databases

router = APIRouter(prefix="/datasets", tags=["Datasets"])


@router.post("/", response_model=DatasetResponse)
async def create_dataset(request: CreateDatasetRequest):
    """
    Create a new dataset.
    """
    try:
        configure_databases()
        
        # Get or create admin user
        user_email = request.user_email or "admin@restaurant.com"
        user = await create_user(
            email=user_email,
            password="admin123",
            is_superuser=True
        )
        
        dataset = await create_authorized_dataset(request.dataset_name, user)
        
        return DatasetResponse(
            id=str(dataset.id),
            name=request.dataset_name
        )
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to create dataset: {str(e)}")

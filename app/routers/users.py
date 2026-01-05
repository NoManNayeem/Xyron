"""
User management API endpoints.
"""

from fastapi import APIRouter, HTTPException
from app.models import UserCreate, UserResponse
from cognee.modules.users.methods import create_user
from config import configure_databases

router = APIRouter(prefix="/users", tags=["Users"])


@router.post("/", response_model=UserResponse)
async def create_user_endpoint(request: UserCreate):
    """
    Create a new user.
    """
    try:
        configure_databases()
        
        user = await create_user(
            email=request.email,
            password=request.password,
            is_superuser=request.is_superuser
        )
        
        return UserResponse(
            id=str(user.id),
            email=user.email,
            is_superuser=user.is_superuser
        )
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to create user: {str(e)}")

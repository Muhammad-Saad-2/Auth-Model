"""
User-related endpoints including protected /users/me endpoint
"""
from fastapi import APIRouter, Depends
from backend.schemas import UserResponse
from backend.auth_utils import get_current_user


router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user: UserResponse = Depends(get_current_user)):
    """Get current user information from JWT token"""
    return current_user
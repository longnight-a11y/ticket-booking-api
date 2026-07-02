from fastapi import APIRouter, Depends, HTTPException, status
from typing import Annotated
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from uuid import UUID

from app.db.models import User
from app.db.schemas import UserCreate, UserResponse
from app.services.service_users import create_user_service, get_me_service, get_user_by_id_service
from app.db.database import get_db
from app.core.auth import get_current_user


router = APIRouter(prefix="/users", tags=["users"])

@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(user: UserCreate, db: Annotated[AsyncSession, Depends(get_db)]):
    return await create_user_service(user, db)


@router.get("/me", response_model=UserResponse)
async def get_me(current_user: Annotated[User, Depends(get_current_user)]):
    return await get_me_service(current_user)


@router.get("/{user_id}", response_model=UserResponse)
async def get_user_by_id(user_id: UUID, db: Annotated[AsyncSession, Depends(get_db)]):
    return await get_user_by_id_service(user_id, db)
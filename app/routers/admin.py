from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Annotated
from uuid import UUID

from app.db.models import User
from app.db.schemas import EventCreate, EventResponse, RoleUpdateRequest
from app.services.service_admin import update_user_role_service, ban_user_service
from app.db.database import get_db
from app.core.role import require_role
from app.core.enums import UserRole


router = APIRouter(prefix="/admin", tags=["admin"])

@router.patch("/users/{user_id}/role")
async def update_user_role(user_id: UUID, body: RoleUpdateRequest, db: Annotated[AsyncSession, Depends(get_db)], 
    current_user: Annotated[User, Depends(require_role([UserRole.ADMIN]))])-> dict:
    return await update_user_role_service(user_id, body.role, db)

@router.post("/users/{user_id}/ban")
async def ban_user(user_id: UUID, db: Annotated[AsyncSession, Depends(get_db)], 
    current_user: Annotated[User, Depends(require_role([UserRole.ADMIN]))])-> dict:
    return await ban_user_service(user_id, db)
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Annotated
from uuid import UUID

from app.db.models import User
from app.db.schemas import EventCreate, EventResponse
from app.services.service_events import create_event_service
from app.db.database import get_db
from app.core.role import require_role
from app.core.enums import UserRole

async def update_user_role_service(user_id: UUID, new_role: UserRole, db: AsyncSession) -> dict:
    # Check if the user exists
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    if user.role == UserRole.ADMIN:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Cannot change role of an admin user")
    if user.role == new_role:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=f"User already has the role {new_role}")
    
    # Update the user's role
    user.role = new_role
    db.add(user)
    await db.commit()
    await db.refresh(user)
    
    return {"message": f"User {user.username} role updated to {new_role} successfully!"}


async def ban_user_service(user_id: UUID, db: AsyncSession) -> dict:
    # Check if the user exists
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    elif user.role == UserRole.ADMIN:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Cannot ban an admin user")
    
    # Ban the user by setting is_active to False
    user.is_active = False
    db.add(user)
    await db.commit()
    await db.refresh(user)
    
    return {"message": f"User {user.username} has been banned successfully!"}
from fastapi import Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from uuid import UUID
import logging

from app.core.auth import create_token
from app.core.config_password import hash_password, verify_password
from app.db.models import User
from app.db.schemas import UserCreate

logger = logging.getLogger(__name__)


async def create_user_service(user: UserCreate, db: AsyncSession):
    # Check if the user already exists
    existing_user = await db.execute(select(User).where(User.email == user.email))
    existing_user = existing_user.scalar_one_or_none()
    if existing_user:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="User already exists")
    
    # Create a new user with the provided username and password
    hashed_password = hash_password(user.password)
    new_user = User(username=user.username, email=user.email, password=hashed_password)
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    logger.info(f"User created: %s (ID: %s)", 
                new_user.username, new_user.id)
    return new_user


async def get_me_service(current_user: User):
    if not current_user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")
    return current_user


async def get_user_by_id_service(user_id: UUID, db: AsyncSession):
    user = await db.execute(select(User).where(User.id == user_id))
    user = user.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import logging

from app.core.auth import create_token
from app.core.config_password import verify_password
from app.db.models import User

logger = logging.getLogger(__name__)


async def login_service(data: OAuth2PasswordRequestForm, db: AsyncSession):
    user = await db.execute(select(User).where(User.username == data.username))
    user = user.scalar_one_or_none()
    if not user or not verify_password(data.password, user.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid username or password")
    # Create and return a token for the authenticated user
    token = create_token({"sub": str(user.id)})
    logger.info(f"User %s (ID: %s) logged in successfully", 
                user.username, user.id)
    return {"access_token": token, "token_type": "bearer"}
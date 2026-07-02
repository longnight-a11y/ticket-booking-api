from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Annotated

from app.db.database import get_db
from app.services.service_auth import login_service


router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login")
async def login(data: Annotated[OAuth2PasswordRequestForm, Depends()], db: Annotated[AsyncSession, Depends(get_db)]):
    # Implementation for login logic
    return await login_service(data, db)
from fastapi import Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from typing import Annotated
from pydantic import Field
from uuid import UUID

from app.core.auth import create_token, get_current_user
from app.core.config_password import hash_password, verify_password
from app.db.models import User, Event
from app.db.schemas import EventCreate, EventUpdate, EventResponse, EventListResponse
from app.core.role import require_role



async def get_event_or_404(event_id: UUID, db: AsyncSession)-> Event:
    result = await db.execute(
        select(Event)
        .where(Event.id == event_id)
        .with_for_update(skip_locked=False)  # Prevent concurrent retrieval of the same event for booking
    )
    event = result.scalar_one_or_none()
    if not event:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Event not found")
    return event

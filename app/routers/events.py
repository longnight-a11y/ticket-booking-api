from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import Annotated
from uuid import UUID

from app.db.models import User, Event
from app.db.schemas import EventCreate, EventUpdate, EventResponse, EventListResponse
from app.services.service_events import create_event_service, get_event_service, get_paginated_events_service
from app.services.service_events import update_event_service, delete_event_service
from app.services.service_booking import book_event_service, cancel_booking_service
from app.db.database import get_db
from app.core.auth import get_current_user
from app.core.role import require_role
from app.core.enums import UserRole


router = APIRouter(prefix="/events", tags=["events"])


@router.post("/", response_model=EventResponse, status_code=status.HTTP_201_CREATED)
async def create_event(event: EventCreate, db: Annotated[AsyncSession, Depends(get_db)],
                       user: User = Depends(require_role([UserRole.ORGANIZER, UserRole.ADMIN]))):
    return await create_event_service(event, db, user)


@router.get("/{event_id}", response_model=EventResponse)
async def get_event(event_id: UUID, db: Annotated[AsyncSession, Depends(get_db)]):
    return await get_event_service(event_id, db)


@router.get("/", response_model=EventListResponse)
async def get_events(db: Annotated[AsyncSession, Depends(get_db)], 
                     page: int = 1, limit: int = Query(default=10, gt=0, le=100)):
    skip = (page - 1) * limit
    events = await get_paginated_events_service(skip, limit, db)
    res = await db.execute(select(func.count(Event.id)))
    total = res.scalar()  # Get the total count from the database
    return EventListResponse(items=events, total=total, page=page, limit=limit)


@router.put("/{event_id}", response_model=EventResponse)
async def update_event(event_id: UUID, event_update: EventUpdate, db: Annotated[AsyncSession, Depends(get_db)],
                       user: User = Depends(require_role([UserRole.ORGANIZER, UserRole.ADMIN]))):
    return await update_event_service(event_id, event_update, db, user)


@router.delete("/{event_id}", response_model=dict)
async def delete_event(event_id: UUID, db: Annotated[AsyncSession, Depends(get_db)],
                       user: User = Depends(require_role([UserRole.ORGANIZER, UserRole.ADMIN]))):
    return await delete_event_service(event_id, db, user)




@router.post("/{event_id}/book", response_model=dict, status_code=status.HTTP_201_CREATED)
async def book_event(event_id: UUID, db: Annotated[AsyncSession, Depends(get_db)],
                       user: Annotated[User, Depends(get_current_user)]):
    return await book_event_service(event_id, db, user)


@router.post("/{event_id}/cancel", response_model=dict)
async def cancel_booking(event_id: UUID, db: Annotated[AsyncSession, Depends(get_db)],
                       user: Annotated[User, Depends(get_current_user)]):
    return await cancel_booking_service(event_id, db, user)
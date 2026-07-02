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
from app.repositories.events import get_event_or_404
from app.core.enums import UserRole


async def create_event_service(event: EventCreate, db: AsyncSession, user: User):
    
    # Create a new event with the provided details
    new_event = Event(
        name=event.name,
        description=event.description,
        starts_at=event.starts_at,
        ends_at=event.ends_at,
        location=event.location,
        capacity=event.capacity,
        remaining_tickets=event.capacity,
        organizer_id=user.id
    )
    db.add(new_event)
    await db.commit()
    await db.refresh(new_event)
    
    return new_event


async def get_event_service(event_id: UUID, db: AsyncSession):
    return await get_event_or_404(event_id, db)


async def get_paginated_events_service(skip: int, limit: int, db: AsyncSession):
    result = await db.execute(select(Event).offset(skip).limit(limit))
    events = result.scalars().all()
    return events


async def update_event_service(event_id: UUID, event_update: EventUpdate, db: AsyncSession, user: User):
    event = await get_event_or_404(event_id, db)
    if event.organizer_id != user.id and user.role != UserRole.ADMIN:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to update this event")
    
    sold_tickets = event.capacity - event.remaining_tickets
    
    # Update the event details
    update_data: dict = event_update.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(event, key, value)
        
    if event.starts_at >= event.ends_at:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Event start time must be before end time"
        )
        
    # Adjust remaining tickets if capacity is changed
    if event_update.capacity is not None:
        if event_update.capacity < sold_tickets:
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, 
                                detail="Capacity cannot be less than the number of tickets already sold")
        else:
            event.remaining_tickets = event_update.capacity - sold_tickets

    db.add(event)
    await db.commit()
    await db.refresh(event)
    
    return event


async def delete_event_service(event_id: UUID, db: AsyncSession, user: User):
    event = await get_event_or_404(event_id, db)
    if event.organizer_id != user.id and user.role != UserRole.ADMIN:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to delete this event")
    
    await db.delete(event)
    await db.commit()
    return {"detail": "Event deleted successfully"}
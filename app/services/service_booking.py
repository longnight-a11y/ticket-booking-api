from fastapi import Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from typing import Annotated
from pydantic import Field
from uuid import UUID
from datetime import datetime, timedelta, timezone
import logging

from app.core.auth import create_token, get_current_user
from app.core.config_password import hash_password, verify_password
from app.db.models import User, Event, Booking
from app.db.schemas import EventCreate, EventUpdate, EventResponse, EventListResponse
from app.core.enums import BookingStatus
from app.core.role import require_role

from app.repositories.events import get_event_or_404


logger = logging.getLogger(__name__)


async def book_event_service(event_id: UUID, db: AsyncSession, user: User):
    event = await get_event_or_404(event_id, db)
    if event.remaining_tickets <= 0:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="No tickets available")
    
    if event.organizer_id == user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, 
                            detail="Organizers cannot book tickets for their own events")
        
    if event.ends_at < datetime.now(timezone.utc).replace(tzinfo=None):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, 
                            detail="Cannot book tickets for events already ended")
    
    already_booked = await db.execute(
        select(Booking)
        .where(Booking.event_id == event_id)
        .where(Booking.user_id == user.id)
        .where(Booking.status == BookingStatus.BOOKED)
    )
    if already_booked.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, 
                            detail="You have already booked a ticket for this event")
    
    # Book a ticket for the user
    event.remaining_tickets -= 1
        
    booking = Booking(user_id=user.id, event_id=event.id)
        
    db.add(booking)
    await db.commit()
    await db.refresh(booking)
    
    logger.info(f"User %s (ID: %s) booked a ticket for event '%s' (ID: %s)", 
                user.username, user.id, event.name, event.id)
    return {"message": "Ticket booked successfully!"}



async def cancel_booking_service(event_id: UUID, db: AsyncSession, user: User):
    event = await get_event_or_404(event_id, db)
    
    booking_result = await db.execute(
        select(Booking)
        .where(Booking.event_id == event_id)
        .where(Booking.user_id == user.id)
    )
    booking = booking_result.scalar_one_or_none()
    
    if not booking:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="You have not booked a ticket for this event.")
    if booking.status == BookingStatus.CANCELLED:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, 
                            detail="Your booking for this event is already cancelled.")
    
    # Cancel the booking
    async with db.begin():
        booking.status = BookingStatus.CANCELLED
        event.remaining_tickets += 1
    
    logger.info(f"User %s (ID: %s) cancelled their booking for event '%s' (ID: %s)",
                user.username, user.id, event.name, event.id)
    return {"message": "Booking cancelled successfully!"}
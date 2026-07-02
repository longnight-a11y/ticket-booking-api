from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator
from uuid import UUID
from datetime import datetime

from app.core.enums import UserRole, BookingStatus

class UserBase(BaseModel):
    username: str
    
    model_config = ConfigDict(from_attributes=True)
    
    
class UserCreate(UserBase):
    email: EmailStr
    password: str = Field(min_length=8)
    
    
class UserResponse(UserBase):
    id: UUID
    email: EmailStr
    role: UserRole
    is_active: bool
    
    
       
        
class EventBase(BaseModel):
    name: str = Field(min_length=1)
    description: str | None = None
    starts_at: datetime
    ends_at: datetime
    location: str
    capacity: int = Field(gt=0)
    
    model_config = ConfigDict(from_attributes=True)
    
    @model_validator(mode="after")
    def check_event_dates(self) -> "EventBase":
        if self.starts_at is not None and self.ends_at is not None and self.starts_at >= self.ends_at:
            raise ValueError("Event start time must be before end time")
        return self
    
    
class EventCreate(EventBase):
    pass
    
    
class EventUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1)
    description: str | None = None
    starts_at: datetime | None = None
    ends_at: datetime | None = None
    location: str | None = None
    capacity: int | None = Field(default=None, gt=0)
    
    model_config = ConfigDict(from_attributes=True)
    
    @model_validator(mode="after")
    def check_event_dates(self) -> "EventBase":
        if self.starts_at is not None and self.ends_at is not None and self.starts_at >= self.ends_at:
            raise ValueError("Event start time must be before end time")
        return self
    

class EventResponse(EventBase):
    remaining_tickets: int
    id: UUID
    organizer_id: UUID
    created_at: datetime
    
class EventSimpleResponse(BaseModel):
    id: UUID
    name: str
    starts_at: datetime
    ends_at: datetime
    location: str
    
    model_config = ConfigDict(from_attributes=True)
    

class EventListResponse(BaseModel):
    items: list[EventSimpleResponse]
    total: int
    page: int
    limit: int
    
    model_config = ConfigDict(from_attributes=True)
    


class BookingBase(BaseModel):
    event_id: UUID
    
    model_config = ConfigDict(from_attributes=True)
    

class BookingCreate(BookingBase):
    pass


class BookingResponse(BookingBase):
    id: UUID
    user_id: UUID
    status: BookingStatus
    booked_at: datetime
    
    
class RoleUpdateRequest(BaseModel):
    role: UserRole
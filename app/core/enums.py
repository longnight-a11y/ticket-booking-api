from enum import Enum

class UserRole(str, Enum):
    USER = "user"
    ORGANIZER = "organizer"
    ADMIN = "admin"
    
class BookingStatus(str, Enum):
    BOOKED = "booked"
    CANCELLED = "cancelled"
    WAITLISTED = "waitlisted"
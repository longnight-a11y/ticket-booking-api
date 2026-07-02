from fastapi import HTTPException, Depends, status

from app.core.auth import get_current_user
from app.db.models import User  # import for type hinting
from app.core.enums import UserRole

def require_role(allowed_role: list[UserRole]):
    def role_checker(current_user: User = Depends(get_current_user)):
        if current_user.role not in allowed_role:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions")
        return current_user
    return role_checker
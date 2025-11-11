from fastapi import Depends
from app.core.security import oauth2_scheme
from app.services.auth_service import auth_service
from app.schemas.user import User


async def get_current_user(token: str = Depends(oauth2_scheme)) -> User:
    return auth_service.get_current_user(token)

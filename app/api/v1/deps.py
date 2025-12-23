from typing import Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
import asyncpg

from ...core.config import settings
from ...schemas.user import TokenData, User
from ...repositories import UserRepository
from ...core.database import get_pool

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


async def get_db_pool() -> asyncpg.Pool:
    return await get_pool()


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    pool: asyncpg.Pool = Depends(get_db_pool)
) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        payload = jwt.decode(
            token, 
            settings.SECRET_KEY, 
            algorithms=[settings.ALGORITHM]
        )
        sub = payload.get("sub")
        email: str = payload.get("email")
        org_id: int = payload.get("org_id")
        role: str = payload.get("role")
        
        if sub is None:
            raise credentials_exception
        
        user_id: int = int(sub)
        
        token_data = TokenData(
            user_id=user_id,
            email=email,
            org_id=org_id,
            role=role
        )
    except JWTError:
        raise credentials_exception
    
    user_repo = UserRepository(pool)
    user = await user_repo.get_by_id(token_data.user_id)
    
    if user is None:
        raise credentials_exception
    
    if not user.get("is_active", False):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is disabled"
        )
    
    return User(
        id=user["id"],
        email=user["email"],
        full_name=user["full_name"],
        org_id=user["org_id"],
        role=user["role"],
        is_active=user["is_active"],
        avatar_url=user.get("avatar_url"),
        phone=user.get("phone"),
        created_at=user.get("created_at"),
        updated_at=user.get("updated_at")
    )


async def get_current_active_user(
    current_user: User = Depends(get_current_user)
) -> User:
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Inactive user"
        )
    return current_user


def require_role(*allowed_roles: str):
    async def role_checker(
        current_user: User = Depends(get_current_active_user)
    ) -> User:
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access denied. Required roles: {', '.join(allowed_roles)}"
            )
        return current_user
    return role_checker


require_admin = require_role("admin")
require_admin_or_gestor = require_role("admin", "gestor")
require_any_role = require_role("admin", "gestor", "kam")

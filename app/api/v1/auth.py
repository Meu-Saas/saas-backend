from datetime import datetime, timedelta
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from jose import jwt
import bcrypt
import asyncpg

from ...core.config import settings
from ...core.database import get_pool
from ...schemas.user import (
    User, UserCreate, UserRegister, UserLogin, Token, 
    UserWithOrg, ForgotPasswordRequest, ResetPasswordRequest, RefreshTokenRequest
)
from ...repositories import UserRepository, OrganizationRepository
from .deps import get_current_active_user, get_db_pool

router = APIRouter()


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))


def get_password_hash(password: str) -> str:
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire, "type": "access"})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt


def create_refresh_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp": expire, "type": "refresh"})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt


@router.post("/login", response_model=Token)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    user_repo = UserRepository(pool)
    user = await user_repo.get_by_email(form_data.username)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not verify_password(form_data.password, user["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not user.get("is_active", False):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is disabled"
        )
    
    token_data = {
        "sub": str(user["id"]),
        "email": user["email"],
        "org_id": user["org_id"],
        "role": user["role"]
    }
    
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(data=token_data, expires_delta=access_token_expires)
    refresh_token = create_refresh_token(data=token_data)
    
    return Token(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )


@router.post("/register", response_model=User)
async def register(
    user_data: UserRegister,
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    org_repo = OrganizationRepository(pool)
    user_repo = UserRepository(pool)
    
    org = await org_repo.get_by_slug(user_data.org_slug)
    
    if org:
        # Organization exists - user is joining an existing org
        if not org.get("is_active", False):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Organization is not active"
            )
        user_role = "kam"  # Regular user joining existing org
    else:
        # Organization doesn't exist - create new org and user becomes admin
        org = await org_repo.create(
            name=user_data.org_slug.replace("-", " ").title(),
            slug=user_data.org_slug
        )
        user_role = "admin"  # First user of new org is admin
    
    existing_user = await user_repo.get_by_email(user_data.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    password_hash = get_password_hash(user_data.password)
    
    user = await user_repo.create(
        email=user_data.email,
        password_hash=password_hash,
        full_name=user_data.full_name,
        org_id=org["id"],
        role=user_role
    )
    
    return User(
        id=user["id"],
        email=user["email"],
        full_name=user["full_name"],
        org_id=user["org_id"],
        role=user["role"],
        is_active=user["is_active"],
        created_at=user.get("created_at"),
        updated_at=user.get("updated_at")
    )


@router.get("/me", response_model=UserWithOrg)
async def get_current_user_info(
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    user_repo = UserRepository(pool)
    user = await user_repo.get_with_org(current_user.id)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return UserWithOrg(
        id=user["id"],
        email=user["email"],
        full_name=user["full_name"],
        org_id=user["org_id"],
        role=user["role"],
        is_active=user["is_active"],
        avatar_url=user.get("avatar_url"),
        phone=user.get("phone"),
        created_at=user.get("created_at"),
        updated_at=user.get("updated_at"),
        org_name=user.get("org_name"),
        org_slug=user.get("org_slug")
    )


@router.post("/forgot-password")
async def forgot_password(
    request: ForgotPasswordRequest,
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    user_repo = UserRepository(pool)
    user = await user_repo.get_by_email(request.email)
    
    return {"message": "If the email exists, a reset link will be sent"}


@router.post("/reset-password")
async def reset_password(
    request: ResetPasswordRequest,
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    try:
        payload = jwt.decode(
            request.token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )
        user_id = payload.get("sub")
        token_type = payload.get("type")
        
        if token_type != "reset":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid token type"
            )
        
        user_repo = UserRepository(pool)
        password_hash = get_password_hash(request.new_password)
        
        success = await user_repo.update_password(user_id, password_hash)
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        return {"message": "Password reset successfully"}
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Token has expired"
        )
    except jwt.JWTError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid token"
        )


@router.post("/refresh", response_model=Token)
async def refresh_token(
    request: RefreshTokenRequest,
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    try:
        payload = jwt.decode(
            request.refresh_token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )
        
        token_type = payload.get("type")
        if token_type != "refresh":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid token type"
            )
        
        user_id = payload.get("sub")
        user_repo = UserRepository(pool)
        user = await user_repo.get_by_id(int(user_id))
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        if not user.get("is_active", False):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User account is disabled"
            )
        
        token_data = {
            "sub": str(user["id"]),
            "email": user["email"],
            "org_id": user["org_id"],
            "role": user["role"]
        }
        
        access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        new_access_token = create_access_token(data=token_data, expires_delta=access_token_expires)
        new_refresh_token = create_refresh_token(data=token_data)
        
        return Token(
            access_token=new_access_token,
            refresh_token=new_refresh_token,
            token_type="bearer",
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token has expired"
        )
    except jwt.JWTError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid refresh token"
        )

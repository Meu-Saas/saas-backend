from datetime import datetime, timedelta
from typing import Optional
from fastapi import HTTPException, status
from app.models.database import db
from app.core.security import verify_password, get_password_hash, create_access_token, decode_token
from app.schemas.user import UserCreate, User, Token
from app.core.config import settings
import uuid


class AuthService:
    def create_user(self, user_data: UserCreate) -> User:
        if user_data.email in db.users:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
        
        user_id = str(uuid.uuid4())
        hashed_password = get_password_hash(user_data.password)
        
        user = {
            "id": user_id,
            "email": user_data.email,
            "full_name": user_data.full_name,
            "hashed_password": hashed_password,
            "created_at": datetime.utcnow()
        }
        
        db.users[user_data.email] = user
        
        return User(
            id=user["id"],
            email=user["email"],
            full_name=user["full_name"],
            created_at=user["created_at"]
        )
    
    def authenticate_user(self, email: str, password: str) -> Optional[dict]:
        user = db.users.get(email)
        if not user:
            return None
        if not verify_password(password, user["hashed_password"]):
            return None
        return user
    
    def login(self, email: str, password: str) -> Token:
        user = self.authenticate_user(email, password)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        access_token = create_access_token(
            data={"sub": user["email"]}, expires_delta=access_token_expires
        )
        
        return Token(access_token=access_token, token_type="bearer")
    
    def get_current_user(self, token: str) -> User:
        payload = decode_token(token)
        if payload is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        email: str = payload.get("sub")
        if email is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        user = db.users.get(email)
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        return User(
            id=user["id"],
            email=user["email"],
            full_name=user["full_name"],
            created_at=user["created_at"]
        )


auth_service = AuthService()

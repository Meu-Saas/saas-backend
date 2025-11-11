from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from app.core.config import settings
from app.core.database import db
import logging
import uuid

logger = logging.getLogger(__name__)

pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")

class AuthServiceDB:
    """Database-backed authentication service"""
    
    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """Verify a password against its hash"""
        return pwd_context.verify(plain_password, hashed_password)
    
    @staticmethod
    def get_password_hash(password: str) -> str:
        """Hash a password"""
        return pwd_context.hash(password)
    
    @staticmethod
    def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
        """Create JWT access token"""
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
        return encoded_jwt
    
    @staticmethod
    def create_reset_token(user_id: int) -> tuple[str, str]:
        """Create password reset token with JTI"""
        jti = str(uuid.uuid4())
        expire = datetime.utcnow() + timedelta(minutes=settings.RESET_TOKEN_EXPIRE_MINUTES)
        to_encode = {
            "sub": str(user_id),
            "jti": jti,
            "purpose": "reset",
            "exp": expire
        }
        token = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
        return token, jti
    
    @staticmethod
    def decode_token(token: str) -> Optional[dict]:
        """Decode and validate JWT token"""
        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
            return payload
        except JWTError:
            return None
    
    async def register_user(self, email: str, password: str, full_name: str) -> Optional[dict]:
        """Register a new user"""
        try:
            async with db.acquire() as conn:
                existing_user = await conn.fetchrow(
                    "SELECT id FROM users WHERE email = $1",
                    email
                )
                
                if existing_user:
                    return None
                
                password_hash = self.get_password_hash(password)
                user = await conn.fetchrow(
                    """
                    INSERT INTO users (email, password_hash, full_name)
                    VALUES ($1, $2, $3)
                    RETURNING id, email, full_name, created_at
                    """,
                    email, password_hash, full_name
                )
                
                return dict(user)
        except Exception as e:
            logger.error(f"Error registering user: {e}")
            return None
    
    async def authenticate_user(self, email: str, password: str) -> Optional[dict]:
        """Authenticate user with email and password"""
        try:
            async with db.acquire() as conn:
                user = await conn.fetchrow(
                    "SELECT id, email, password_hash, full_name FROM users WHERE email = $1",
                    email
                )
                
                if not user:
                    return None
                
                if not self.verify_password(password, user['password_hash']):
                    return None
                
                return {
                    "id": user['id'],
                    "email": user['email'],
                    "full_name": user['full_name']
                }
        except Exception as e:
            logger.error(f"Error authenticating user: {e}")
            return None
    
    async def get_user_by_email(self, email: str) -> Optional[dict]:
        """Get user by email"""
        try:
            async with db.acquire() as conn:
                user = await conn.fetchrow(
                    "SELECT id, email, full_name FROM users WHERE email = $1",
                    email
                )
                return dict(user) if user else None
        except Exception as e:
            logger.error(f"Error getting user by email: {e}")
            return None
    
    async def get_user_by_id(self, user_id: int) -> Optional[dict]:
        """Get user by ID"""
        try:
            async with db.acquire() as conn:
                user = await conn.fetchrow(
                    "SELECT id, email, full_name FROM users WHERE id = $1",
                    user_id
                )
                return dict(user) if user else None
        except Exception as e:
            logger.error(f"Error getting user by ID: {e}")
            return None
    
    async def store_reset_token(self, user_id: int, jti: str, expires_at: datetime) -> bool:
        """Store password reset token"""
        try:
            async with db.acquire() as conn:
                await conn.execute(
                    """
                    INSERT INTO password_reset_tokens (user_id, token_jti, expires_at)
                    VALUES ($1, $2, $3)
                    """,
                    user_id, jti, expires_at
                )
                return True
        except Exception as e:
            logger.error(f"Error storing reset token: {e}")
            return False
    
    async def validate_reset_token(self, jti: str) -> bool:
        """Validate that reset token hasn't been used"""
        try:
            async with db.acquire() as conn:
                token = await conn.fetchrow(
                    """
                    SELECT used, expires_at FROM password_reset_tokens
                    WHERE token_jti = $1
                    """,
                    jti
                )
                
                if not token:
                    return False
                
                if token['used']:
                    return False
                
                if token['expires_at'] < datetime.utcnow():
                    return False
                
                return True
        except Exception as e:
            logger.error(f"Error validating reset token: {e}")
            return False
    
    async def mark_token_used(self, jti: str) -> bool:
        """Mark reset token as used"""
        try:
            async with db.acquire() as conn:
                await conn.execute(
                    "UPDATE password_reset_tokens SET used = TRUE WHERE token_jti = $1",
                    jti
                )
                return True
        except Exception as e:
            logger.error(f"Error marking token as used: {e}")
            return False
    
    async def update_password(self, user_id: int, new_password: str) -> bool:
        """Update user password"""
        try:
            password_hash = self.get_password_hash(new_password)
            async with db.acquire() as conn:
                await conn.execute(
                    "UPDATE users SET password_hash = $1 WHERE id = $2",
                    password_hash, user_id
                )
                return True
        except Exception as e:
            logger.error(f"Error updating password: {e}")
            return False

auth_service_db = AuthServiceDB()

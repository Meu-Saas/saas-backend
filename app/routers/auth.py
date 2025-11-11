from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel, EmailStr
from datetime import datetime, timedelta
from app.schemas.user import UserCreate, User, Token
from app.services.auth_service_db import auth_service_db
from app.services.email_service import email_service
from app.dependencies import get_current_user
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/auth", tags=["authentication"])


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str


@router.post("/register", response_model=User, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserCreate):
    """Register a new user"""
    try:
        user = await auth_service_db.register_user(
            email=user_data.email,
            password=user_data.password,
            full_name=user_data.full_name
        )
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email já cadastrado"
            )
        
        return User(
            id=user['id'],
            email=user['email'],
            full_name=user['full_name'],
            created_at=user.get('created_at')
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error during registration: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro ao processar registro"
        )


@router.post("/login", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    """Login with email and password"""
    user = await auth_service_db.authenticate_user(form_data.username, form_data.password)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email ou senha incorretos",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = auth_service_db.create_access_token(
        data={"sub": user['email']}, expires_delta=access_token_expires
    )
    
    return Token(access_token=access_token, token_type="bearer")


@router.get("/me", response_model=User)
async def get_me(current_user: User = Depends(get_current_user)):
    """Get current user information"""
    return current_user


@router.post("/forgot-password", status_code=status.HTTP_200_OK)
async def forgot_password(request: ForgotPasswordRequest):
    """Request password reset - always returns 200 to prevent user enumeration"""
    try:
        user = await auth_service_db.get_user_by_email(request.email)
        
        if user:
            reset_token, jti = auth_service_db.create_reset_token(user['id'])
            expires_at = datetime.utcnow() + timedelta(minutes=settings.RESET_TOKEN_EXPIRE_MINUTES)
            
            await auth_service_db.store_reset_token(user['id'], jti, expires_at)
            
            await email_service.send_password_reset_email(user['email'], reset_token)
            
            logger.info(f"Password reset requested for user {user['id']}")
    except Exception as e:
        logger.error(f"Error in forgot password: {e}")
    
    return {
        "message": "Se o email existir em nossa base, você receberá instruções para redefinir sua senha"
    }


@router.post("/reset-password", status_code=status.HTTP_200_OK)
async def reset_password(request: ResetPasswordRequest):
    """Reset password with token"""
    payload = auth_service_db.decode_token(request.token)
    
    if not payload or payload.get("purpose") != "reset":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Token inválido ou expirado"
        )
    
    jti = payload.get("jti")
    user_id = int(payload.get("sub"))
    
    is_valid = await auth_service_db.validate_reset_token(jti)
    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Token inválido ou já utilizado"
        )
    
    success = await auth_service_db.update_password(user_id, request.new_password)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro ao atualizar senha"
        )
    
    await auth_service_db.mark_token_used(jti)
    
    logger.info(f"Password reset successful for user {user_id}")
    
    return {"message": "Senha redefinida com sucesso"}

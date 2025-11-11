from fastapi import APIRouter, Depends, HTTPException, status
from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel
from app.schemas.user import User
from app.schemas.account import AccountCreate, AccountUpdate
from app.dependencies import get_current_user
from app.core.database import db
from app.models.database import KAMStage
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/accounts", tags=["accounts"])


class AccountResponse(BaseModel):
    id: int
    user_id: int
    name: str
    industry: Optional[str]
    description: Optional[str]
    kam_stage: str
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


@router.post("", response_model=AccountResponse, status_code=status.HTTP_201_CREATED)
async def create_account(
    account_data: AccountCreate,
    current_user: User = Depends(get_current_user)
):
    """Create new account"""
    async with db.acquire() as conn:
        account = await conn.fetchrow(
            """
            INSERT INTO accounts (user_id, name, industry, description, kam_stage)
            VALUES ($1, $2, $3, $4, $5)
            RETURNING id, user_id, name, industry, description, kam_stage, created_at, updated_at
            """,
            current_user.id, account_data.name, account_data.industry, 
            account_data.description, account_data.kam_stage.value
        )
    
    return AccountResponse(**dict(account))


@router.get("", response_model=List[AccountResponse])
async def get_accounts(current_user: User = Depends(get_current_user)):
    """Get all accounts for current user"""
    async with db.acquire() as conn:
        accounts = await conn.fetch(
            """
            SELECT id, user_id, name, industry, description, kam_stage, created_at, updated_at
            FROM accounts
            WHERE user_id = $1
            ORDER BY created_at DESC
            """,
            current_user.id
        )
    
    return [AccountResponse(**dict(a)) for a in accounts]


@router.get("/{account_id}", response_model=AccountResponse)
async def get_account(
    account_id: int,
    current_user: User = Depends(get_current_user)
):
    """Get specific account"""
    async with db.acquire() as conn:
        account = await conn.fetchrow(
            """
            SELECT id, user_id, name, industry, description, kam_stage, created_at, updated_at
            FROM accounts
            WHERE id = $1 AND user_id = $2
            """,
            account_id, current_user.id
        )
    
    if not account:
        raise HTTPException(status_code=404, detail="Conta não encontrada")
    
    return AccountResponse(**dict(account))


@router.put("/{account_id}", response_model=AccountResponse)
async def update_account(
    account_id: int,
    account_data: AccountUpdate,
    current_user: User = Depends(get_current_user)
):
    """Update account"""
    update_fields = []
    update_values = []
    param_count = 1
    
    for field, value in account_data.dict(exclude_unset=True).items():
        if value is not None:
            if field == "kam_stage" and isinstance(value, KAMStage):
                value = value.value
            update_fields.append(f"{field} = ${param_count}")
            update_values.append(value)
            param_count += 1
    
    if not update_fields:
        raise HTTPException(status_code=400, detail="Nenhum campo para atualizar")
    
    update_values.extend([account_id, current_user.id])
    
    async with db.acquire() as conn:
        account = await conn.fetchrow(
            f"""
            UPDATE accounts SET {', '.join(update_fields)}
            WHERE id = ${param_count} AND user_id = ${param_count + 1}
            RETURNING id, user_id, name, industry, description, kam_stage, created_at, updated_at
            """,
            *update_values
        )
    
    if not account:
        raise HTTPException(status_code=404, detail="Conta não encontrada")
    
    return AccountResponse(**dict(account))


@router.delete("/{account_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_account(
    account_id: int,
    current_user: User = Depends(get_current_user)
):
    """Delete account"""
    async with db.acquire() as conn:
        result = await conn.execute(
            "DELETE FROM accounts WHERE id = $1 AND user_id = $2",
            account_id, current_user.id
        )
    
    if result == "DELETE 0":
        raise HTTPException(status_code=404, detail="Conta não encontrada")
    
    return None

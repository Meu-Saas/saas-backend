from fastapi import APIRouter, Depends, HTTPException, status
from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel
from decimal import Decimal
from app.schemas.user import User
from app.dependencies import get_current_user
from app.core.database import db
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/accounts", tags=["accounts"])


class AccountCreate(BaseModel):
    name: str
    industry: Optional[str] = None
    revenue: Optional[Decimal] = None
    lifecycle_stage: str
    contact_name: Optional[str] = None
    contact_email: Optional[str] = None
    contact_phone: Optional[str] = None
    notes: Optional[str] = None


class AccountUpdate(BaseModel):
    name: Optional[str] = None
    industry: Optional[str] = None
    revenue: Optional[Decimal] = None
    lifecycle_stage: Optional[str] = None
    contact_name: Optional[str] = None
    contact_email: Optional[str] = None
    contact_phone: Optional[str] = None
    notes: Optional[str] = None


class AccountResponse(BaseModel):
    id: int
    user_id: int
    name: str
    industry: Optional[str]
    revenue: Optional[Decimal]
    lifecycle_stage: str
    contact_name: Optional[str]
    contact_email: Optional[str]
    contact_phone: Optional[str]
    notes: Optional[str]
    created_at: datetime
    updated_at: datetime


@router.post("", response_model=AccountResponse, status_code=status.HTTP_201_CREATED)
async def create_account(
    account_data: AccountCreate,
    current_user: User = Depends(get_current_user)
):
    """Create new account"""
    async with db.acquire() as conn:
        account = await conn.fetchrow(
            """
            INSERT INTO accounts (user_id, name, industry, revenue, lifecycle_stage, 
                                 contact_name, contact_email, contact_phone, notes)
            VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9)
            RETURNING id, user_id, name, industry, revenue, lifecycle_stage,
                      contact_name, contact_email, contact_phone, notes, created_at, updated_at
            """,
            current_user.id, account_data.name, account_data.industry, account_data.revenue,
            account_data.lifecycle_stage, account_data.contact_name, account_data.contact_email,
            account_data.contact_phone, account_data.notes
        )
    
    return AccountResponse(**dict(account))


@router.get("", response_model=List[AccountResponse])
async def get_accounts(current_user: User = Depends(get_current_user)):
    """Get all accounts for current user"""
    async with db.acquire() as conn:
        accounts = await conn.fetch(
            """
            SELECT id, user_id, name, industry, revenue, lifecycle_stage,
                   contact_name, contact_email, contact_phone, notes, created_at, updated_at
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
            SELECT id, user_id, name, industry, revenue, lifecycle_stage,
                   contact_name, contact_email, contact_phone, notes, created_at, updated_at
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
            RETURNING id, user_id, name, industry, revenue, lifecycle_stage,
                      contact_name, contact_email, contact_phone, notes, created_at, updated_at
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

from fastapi import APIRouter, Depends, HTTPException, status
from typing import List, Optional
from datetime import datetime, date
from pydantic import BaseModel
from decimal import Decimal
from app.schemas.user import User
from app.dependencies import get_current_user
from app.core.database import db
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/opportunities", tags=["opportunities"])


class OpportunityCreate(BaseModel):
    account_id: int
    title: str
    value: Decimal
    status: str
    expected_close_date: Optional[date] = None
    notes: Optional[str] = None


class OpportunityUpdate(BaseModel):
    title: Optional[str] = None
    value: Optional[Decimal] = None
    status: Optional[str] = None
    expected_close_date: Optional[date] = None
    notes: Optional[str] = None


class OpportunityResponse(BaseModel):
    id: int
    user_id: int
    account_id: int
    title: str
    value: Decimal
    status: str
    expected_close_date: Optional[date]
    notes: Optional[str]
    created_at: datetime
    updated_at: datetime


@router.post("", response_model=OpportunityResponse, status_code=status.HTTP_201_CREATED)
async def create_opportunity(
    opportunity_data: OpportunityCreate,
    current_user: User = Depends(get_current_user)
):
    """Create new opportunity"""
    async with db.acquire() as conn:
        account = await conn.fetchrow(
            "SELECT id FROM accounts WHERE id = $1 AND user_id = $2",
            opportunity_data.account_id, current_user.id
        )
        
        if not account:
            raise HTTPException(status_code=404, detail="Conta não encontrada")
        
        opportunity = await conn.fetchrow(
            """
            INSERT INTO opportunities (user_id, account_id, title, value, status, 
                                      expected_close_date, notes)
            VALUES ($1, $2, $3, $4, $5, $6, $7)
            RETURNING id, user_id, account_id, title, value, status,
                      expected_close_date, notes, created_at, updated_at
            """,
            current_user.id, opportunity_data.account_id, opportunity_data.title,
            opportunity_data.value, opportunity_data.status, opportunity_data.expected_close_date,
            opportunity_data.notes
        )
    
    return OpportunityResponse(**dict(opportunity))


@router.get("", response_model=List[OpportunityResponse])
async def get_opportunities(current_user: User = Depends(get_current_user)):
    """Get all opportunities for current user"""
    async with db.acquire() as conn:
        opportunities = await conn.fetch(
            """
            SELECT id, user_id, account_id, title, value, status,
                   expected_close_date, notes, created_at, updated_at
            FROM opportunities
            WHERE user_id = $1
            ORDER BY created_at DESC
            """,
            current_user.id
        )
    
    return [OpportunityResponse(**dict(o)) for o in opportunities]


@router.get("/{opportunity_id}", response_model=OpportunityResponse)
async def get_opportunity(
    opportunity_id: int,
    current_user: User = Depends(get_current_user)
):
    """Get specific opportunity"""
    async with db.acquire() as conn:
        opportunity = await conn.fetchrow(
            """
            SELECT id, user_id, account_id, title, value, status,
                   expected_close_date, notes, created_at, updated_at
            FROM opportunities
            WHERE id = $1 AND user_id = $2
            """,
            opportunity_id, current_user.id
        )
    
    if not opportunity:
        raise HTTPException(status_code=404, detail="Oportunidade não encontrada")
    
    return OpportunityResponse(**dict(opportunity))


@router.put("/{opportunity_id}", response_model=OpportunityResponse)
async def update_opportunity(
    opportunity_id: int,
    opportunity_data: OpportunityUpdate,
    current_user: User = Depends(get_current_user)
):
    """Update opportunity"""
    update_fields = []
    update_values = []
    param_count = 1
    
    for field, value in opportunity_data.dict(exclude_unset=True).items():
        if value is not None:
            update_fields.append(f"{field} = ${param_count}")
            update_values.append(value)
            param_count += 1
    
    if not update_fields:
        raise HTTPException(status_code=400, detail="Nenhum campo para atualizar")
    
    update_values.extend([opportunity_id, current_user.id])
    
    async with db.acquire() as conn:
        opportunity = await conn.fetchrow(
            f"""
            UPDATE opportunities SET {', '.join(update_fields)}
            WHERE id = ${param_count} AND user_id = ${param_count + 1}
            RETURNING id, user_id, account_id, title, value, status,
                      expected_close_date, notes, created_at, updated_at
            """,
            *update_values
        )
    
    if not opportunity:
        raise HTTPException(status_code=404, detail="Oportunidade não encontrada")
    
    return OpportunityResponse(**dict(opportunity))


@router.delete("/{opportunity_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_opportunity(
    opportunity_id: int,
    current_user: User = Depends(get_current_user)
):
    """Delete opportunity"""
    async with db.acquire() as conn:
        result = await conn.execute(
            "DELETE FROM opportunities WHERE id = $1 AND user_id = $2",
            opportunity_id, current_user.id
        )
    
    if result == "DELETE 0":
        raise HTTPException(status_code=404, detail="Oportunidade não encontrada")
    
    return None

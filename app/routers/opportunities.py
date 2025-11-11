from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from datetime import datetime
import uuid
from app.schemas.opportunity import OpportunityCreate, Opportunity, OpportunityUpdate
from app.schemas.user import User
from app.dependencies import get_current_user
from app.models.database import db

router = APIRouter(prefix="/opportunities", tags=["opportunities"])


@router.post("", response_model=Opportunity, status_code=status.HTTP_201_CREATED)
async def create_opportunity(
    opportunity_data: OpportunityCreate,
    current_user: User = Depends(get_current_user)
):
    account = db.accounts.get(opportunity_data.account_id)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    if account["user_id"] != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    opportunity_id = str(uuid.uuid4())
    now = datetime.utcnow()
    
    opportunity = {
        "id": opportunity_id,
        "user_id": current_user.id,
        "account_id": opportunity_data.account_id,
        "title": opportunity_data.title,
        "description": opportunity_data.description,
        "value": opportunity_data.value,
        "status": opportunity_data.status,
        "expected_close_date": opportunity_data.expected_close_date,
        "created_at": now,
        "updated_at": now
    }
    
    db.opportunities[opportunity_id] = opportunity
    
    return Opportunity(**opportunity)


@router.get("", response_model=List[Opportunity])
async def get_opportunities(current_user: User = Depends(get_current_user)):
    user_opportunities = [
        Opportunity(**opp)
        for opp in db.opportunities.values()
        if opp["user_id"] == current_user.id
    ]
    return user_opportunities


@router.get("/{opportunity_id}", response_model=Opportunity)
async def get_opportunity(
    opportunity_id: str,
    current_user: User = Depends(get_current_user)
):
    opportunity = db.opportunities.get(opportunity_id)
    if not opportunity:
        raise HTTPException(status_code=404, detail="Opportunity not found")
    if opportunity["user_id"] != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    return Opportunity(**opportunity)


@router.put("/{opportunity_id}", response_model=Opportunity)
async def update_opportunity(
    opportunity_id: str,
    opportunity_data: OpportunityUpdate,
    current_user: User = Depends(get_current_user)
):
    opportunity = db.opportunities.get(opportunity_id)
    if not opportunity:
        raise HTTPException(status_code=404, detail="Opportunity not found")
    if opportunity["user_id"] != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    update_data = opportunity_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        opportunity[field] = value
    
    opportunity["updated_at"] = datetime.utcnow()
    
    return Opportunity(**opportunity)


@router.delete("/{opportunity_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_opportunity(
    opportunity_id: str,
    current_user: User = Depends(get_current_user)
):
    opportunity = db.opportunities.get(opportunity_id)
    if not opportunity:
        raise HTTPException(status_code=404, detail="Opportunity not found")
    if opportunity["user_id"] != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    del db.opportunities[opportunity_id]
    return None


@router.get("/account/{account_id}", response_model=List[Opportunity])
async def get_account_opportunities(
    account_id: str,
    current_user: User = Depends(get_current_user)
):
    account = db.accounts.get(account_id)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    if account["user_id"] != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    opportunities = [
        Opportunity(**opp)
        for opp in db.opportunities.values()
        if opp["account_id"] == account_id
    ]
    return opportunities

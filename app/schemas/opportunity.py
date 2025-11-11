from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from app.models.database import OpportunityStatus


class OpportunityBase(BaseModel):
    account_id: str
    title: str
    description: Optional[str] = None
    value: Optional[float] = None
    status: OpportunityStatus = OpportunityStatus.LEAD
    expected_close_date: Optional[datetime] = None


class OpportunityCreate(OpportunityBase):
    pass


class OpportunityUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    value: Optional[float] = None
    status: Optional[OpportunityStatus] = None
    expected_close_date: Optional[datetime] = None


class Opportunity(OpportunityBase):
    id: str
    user_id: str
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

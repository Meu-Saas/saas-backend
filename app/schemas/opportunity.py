from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List
from datetime import datetime, date


class PipelineStageBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    color: str = Field(default="#6B7280", pattern=r'^#[0-9A-Fa-f]{6}$')
    probability: int = Field(default=0, ge=0, le=100)
    sort_order: int = 0


class PipelineStageCreate(PipelineStageBase):
    pass


class PipelineStageUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    color: Optional[str] = Field(None, pattern=r'^#[0-9A-Fa-f]{6}$')
    probability: Optional[int] = Field(None, ge=0, le=100)
    sort_order: Optional[int] = None
    is_active: Optional[bool] = None


class PipelineStage(PipelineStageBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    org_id: int
    is_active: bool = True
    created_at: Optional[datetime] = None


class OpportunityBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    account_id: int
    description: Optional[str] = None
    value: Optional[float] = Field(None, ge=0)
    stage_id: Optional[int] = None
    probability: int = Field(default=0, ge=0, le=100)
    expected_close_date: Optional[date] = None
    origin: Optional[str] = Field(None, max_length=100)
    notes: Optional[str] = None


class OpportunityCreate(OpportunityBase):
    pass


class OpportunityUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    account_id: Optional[int] = None
    description: Optional[str] = None
    value: Optional[float] = Field(None, ge=0)
    stage_id: Optional[int] = None
    probability: Optional[int] = Field(None, ge=0, le=100)
    expected_close_date: Optional[date] = None
    origin: Optional[str] = Field(None, max_length=100)
    notes: Optional[str] = None


class Opportunity(OpportunityBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    org_id: int
    user_id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class OpportunityWithDetails(Opportunity):
    account_name: Optional[str] = None
    stage_name: Optional[str] = None
    stage_color: Optional[str] = None
    kam_name: Optional[str] = None


class OpportunityStageHistory(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    opportunity_id: int
    from_stage_id: Optional[int] = None
    to_stage_id: Optional[int] = None
    from_stage_name: Optional[str] = None
    to_stage_name: Optional[str] = None
    changed_by: Optional[int] = None
    changed_by_name: Optional[str] = None
    changed_at: datetime


class OpportunityStakeholder(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    opportunity_id: int
    contact_id: int
    contact_name: Optional[str] = None
    contact_role: Optional[str] = None
    role_in_deal: Optional[str] = None
    created_at: Optional[datetime] = None


class OpportunityStakeholderCreate(BaseModel):
    contact_id: int
    role_in_deal: Optional[str] = None


class KanbanColumn(BaseModel):
    stage: PipelineStage
    opportunities: List[OpportunityWithDetails]
    total_value: float = 0
    count: int = 0


class KanbanBoard(BaseModel):
    columns: List[KanbanColumn]
    total_value: float = 0
    total_count: int = 0

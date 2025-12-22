from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime
from ..models.enums import ActivityStatus


class ActivityTypeBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    icon: Optional[str] = Field(None, max_length=50)
    color: str = Field(default="#6B7280", pattern=r'^#[0-9A-Fa-f]{6}$')
    sort_order: int = 0


class ActivityTypeCreate(ActivityTypeBase):
    pass


class ActivityTypeUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    icon: Optional[str] = Field(None, max_length=50)
    color: Optional[str] = Field(None, pattern=r'^#[0-9A-Fa-f]{6}$')
    sort_order: Optional[int] = None
    is_active: Optional[bool] = None


class ActivityType(ActivityTypeBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    org_id: int
    is_active: bool = True
    created_at: Optional[datetime] = None


class ActivityBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    account_id: Optional[int] = None
    opportunity_id: Optional[int] = None
    contact_id: Optional[int] = None
    type_id: Optional[int] = None
    description: Optional[str] = None
    scheduled_at: Optional[datetime] = None


class ActivityCreate(ActivityBase):
    pass


class ActivityUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    account_id: Optional[int] = None
    opportunity_id: Optional[int] = None
    contact_id: Optional[int] = None
    type_id: Optional[int] = None
    description: Optional[str] = None
    scheduled_at: Optional[datetime] = None
    status: Optional[ActivityStatus] = None


class ActivityComplete(BaseModel):
    notes: Optional[str] = None


class ActivityReschedule(BaseModel):
    scheduled_at: datetime
    notes: Optional[str] = None


class Activity(ActivityBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    org_id: int
    user_id: int
    status: ActivityStatus = ActivityStatus.PENDING
    completed_at: Optional[datetime] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class ActivityWithDetails(Activity):
    account_name: Optional[str] = None
    opportunity_title: Optional[str] = None
    contact_name: Optional[str] = None
    type_name: Optional[str] = None
    type_icon: Optional[str] = None
    type_color: Optional[str] = None
    user_name: Optional[str] = None


class ActivitySummary(BaseModel):
    total: int = 0
    pending: int = 0
    completed: int = 0
    overdue: int = 0
    today: int = 0

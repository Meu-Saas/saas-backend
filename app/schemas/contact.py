from pydantic import BaseModel, Field, ConfigDict, EmailStr
from typing import Optional
from datetime import datetime
from ..models.enums import SupportLevel, RelationshipLevel


class ContactBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    account_id: Optional[int] = None
    role: Optional[str] = Field(None, max_length=100)
    department: Optional[str] = Field(None, max_length=100)
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(None, max_length=50)
    mobile: Optional[str] = Field(None, max_length=50)
    linkedin_url: Optional[str] = Field(None, max_length=500)
    is_key_stakeholder: bool = False
    power_level: Optional[int] = Field(None, ge=1, le=5)
    support_level: Optional[SupportLevel] = None
    relationship_level: Optional[RelationshipLevel] = None
    manager_id: Optional[int] = None
    show_in_orgchart: bool = True
    engagement_objective: Optional[str] = None
    engagement_strategy: Optional[str] = None
    notes: Optional[str] = None


class ContactCreate(ContactBase):
    pass


class ContactUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    account_id: Optional[int] = None
    role: Optional[str] = Field(None, max_length=100)
    department: Optional[str] = Field(None, max_length=100)
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(None, max_length=50)
    mobile: Optional[str] = Field(None, max_length=50)
    linkedin_url: Optional[str] = Field(None, max_length=500)
    is_key_stakeholder: Optional[bool] = None
    power_level: Optional[int] = Field(None, ge=1, le=5)
    support_level: Optional[SupportLevel] = None
    relationship_level: Optional[RelationshipLevel] = None
    manager_id: Optional[int] = None
    show_in_orgchart: Optional[bool] = None
    engagement_objective: Optional[str] = None
    engagement_strategy: Optional[str] = None
    notes: Optional[str] = None


class Contact(ContactBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    org_id: int
    user_id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class ContactWithAccount(Contact):
    account_name: Optional[str] = None


class ContactForOrgChart(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    name: str
    role: Optional[str] = None
    department: Optional[str] = None
    power_level: Optional[int] = None
    support_level: Optional[SupportLevel] = None
    relationship_level: Optional[RelationshipLevel] = None
    manager_id: Optional[int] = None
    value_zone_badge: Optional[str] = None

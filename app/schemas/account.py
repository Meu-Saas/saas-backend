from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime
from ..models.enums import AccountStatus


class AccountCategoryBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    color: str = Field(default="#6B7280", pattern=r'^#[0-9A-Fa-f]{6}$')
    description: Optional[str] = None
    sort_order: int = 0


class AccountCategoryCreate(AccountCategoryBase):
    pass


class AccountCategoryUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    color: Optional[str] = Field(None, pattern=r'^#[0-9A-Fa-f]{6}$')
    description: Optional[str] = None
    sort_order: Optional[int] = None
    is_active: Optional[bool] = None


class AccountCategory(AccountCategoryBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    org_id: int
    is_active: bool = True
    created_at: Optional[datetime] = None


class AccountBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    cnpj: Optional[str] = Field(None, max_length=20)
    website: Optional[str] = Field(None, max_length=255)
    segment: Optional[str] = Field(None, max_length=100)
    region: Optional[str] = Field(None, max_length=100)
    city: Optional[str] = Field(None, max_length=100)
    state: Optional[str] = Field(None, max_length=50)
    estimated_revenue: Optional[float] = None
    employee_count: Optional[int] = None
    category_id: Optional[int] = None
    status: AccountStatus = AccountStatus.ACTIVE
    is_strategic: bool = False
    notes: Optional[str] = None


class AccountCreate(AccountBase):
    pass


class AccountUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    cnpj: Optional[str] = Field(None, max_length=20)
    website: Optional[str] = Field(None, max_length=255)
    segment: Optional[str] = Field(None, max_length=100)
    region: Optional[str] = Field(None, max_length=100)
    city: Optional[str] = Field(None, max_length=100)
    state: Optional[str] = Field(None, max_length=50)
    estimated_revenue: Optional[float] = None
    employee_count: Optional[int] = None
    category_id: Optional[int] = None
    status: Optional[AccountStatus] = None
    is_strategic: Optional[bool] = None
    notes: Optional[str] = None


class Account(AccountBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    org_id: int
    user_id: int
    prioritization_score: float = 0
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class AccountWithCategory(Account):
    category_name: Optional[str] = None
    category_color: Optional[str] = None


class AccountWithStats(AccountWithCategory):
    contact_count: int = 0
    opportunity_count: int = 0
    opportunity_value: float = 0
    last_interaction_date: Optional[datetime] = None
    kam_name: Optional[str] = None

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime
from .base import BaseSchema, TimestampMixin


class OrganizationBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    slug: str = Field(..., min_length=1, max_length=100, pattern=r'^[a-z0-9-]+$')
    logo_url: Optional[str] = None
    settings: Optional[Dict[str, Any]] = None


class OrganizationCreate(OrganizationBase):
    pass


class OrganizationUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    logo_url: Optional[str] = None
    settings: Optional[Dict[str, Any]] = None
    is_active: Optional[bool] = None


class Organization(OrganizationBase, TimestampMixin, BaseSchema):
    id: int
    is_active: bool = True


class OrganizationWithStats(Organization):
    user_count: int = 0
    account_count: int = 0

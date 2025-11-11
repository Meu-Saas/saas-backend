from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from app.models.database import KAMStage


class AccountBase(BaseModel):
    name: str
    industry: Optional[str] = None
    description: Optional[str] = None
    kam_stage: KAMStage = KAMStage.DISCOVERY


class AccountCreate(AccountBase):
    pass


class AccountUpdate(BaseModel):
    name: Optional[str] = None
    industry: Optional[str] = None
    description: Optional[str] = None
    kam_stage: Optional[KAMStage] = None


class Account(AccountBase):
    id: str
    user_id: str
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class ContactBase(BaseModel):
    account_id: str
    name: str
    role: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    is_key_stakeholder: bool = False


class ContactCreate(ContactBase):
    pass


class Contact(ContactBase):
    id: str
    user_id: str
    created_at: datetime
    
    class Config:
        from_attributes = True

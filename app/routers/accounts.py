from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from datetime import datetime
import uuid
from app.schemas.account import AccountCreate, Account, AccountUpdate, ContactCreate, Contact
from app.schemas.user import User
from app.dependencies import get_current_user
from app.models.database import db

router = APIRouter(prefix="/accounts", tags=["accounts"])


@router.post("", response_model=Account, status_code=status.HTTP_201_CREATED)
async def create_account(
    account_data: AccountCreate,
    current_user: User = Depends(get_current_user)
):
    account_id = str(uuid.uuid4())
    now = datetime.utcnow()
    
    account = {
        "id": account_id,
        "user_id": current_user.id,
        "name": account_data.name,
        "industry": account_data.industry,
        "description": account_data.description,
        "kam_stage": account_data.kam_stage,
        "created_at": now,
        "updated_at": now
    }
    
    db.accounts[account_id] = account
    
    return Account(**account)


@router.get("", response_model=List[Account])
async def get_accounts(current_user: User = Depends(get_current_user)):
    user_accounts = [
        Account(**account) 
        for account in db.accounts.values() 
        if account["user_id"] == current_user.id
    ]
    return user_accounts


@router.get("/{account_id}", response_model=Account)
async def get_account(
    account_id: str,
    current_user: User = Depends(get_current_user)
):
    account = db.accounts.get(account_id)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    if account["user_id"] != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    return Account(**account)


@router.put("/{account_id}", response_model=Account)
async def update_account(
    account_id: str,
    account_data: AccountUpdate,
    current_user: User = Depends(get_current_user)
):
    account = db.accounts.get(account_id)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    if account["user_id"] != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    update_data = account_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        account[field] = value
    
    account["updated_at"] = datetime.utcnow()
    
    return Account(**account)


@router.delete("/{account_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_account(
    account_id: str,
    current_user: User = Depends(get_current_user)
):
    account = db.accounts.get(account_id)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    if account["user_id"] != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    del db.accounts[account_id]
    
    contacts_to_delete = [
        contact_id for contact_id, contact in db.contacts.items()
        if contact["account_id"] == account_id
    ]
    for contact_id in contacts_to_delete:
        del db.contacts[contact_id]
    
    return None


@router.post("/{account_id}/contacts", response_model=Contact, status_code=status.HTTP_201_CREATED)
async def create_contact(
    account_id: str,
    contact_data: ContactCreate,
    current_user: User = Depends(get_current_user)
):
    account = db.accounts.get(account_id)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    if account["user_id"] != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    contact_id = str(uuid.uuid4())
    
    contact = {
        "id": contact_id,
        "user_id": current_user.id,
        "account_id": account_id,
        "name": contact_data.name,
        "role": contact_data.role,
        "email": contact_data.email,
        "phone": contact_data.phone,
        "is_key_stakeholder": contact_data.is_key_stakeholder,
        "created_at": datetime.utcnow()
    }
    
    db.contacts[contact_id] = contact
    
    return Contact(**contact)


@router.get("/{account_id}/contacts", response_model=List[Contact])
async def get_account_contacts(
    account_id: str,
    current_user: User = Depends(get_current_user)
):
    account = db.accounts.get(account_id)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    if account["user_id"] != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    contacts = [
        Contact(**contact)
        for contact in db.contacts.values()
        if contact["account_id"] == account_id
    ]
    return contacts

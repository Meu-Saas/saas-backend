from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
import asyncpg

from ...core.database import get_pool
from ...schemas.contact import (
    Contact, ContactCreate, ContactUpdate, ContactWithAccount
)
from ...schemas.base import PaginatedResponse
from ...schemas.user import User
from ...repositories import ContactRepository
from .deps import get_current_active_user, get_db_pool

router = APIRouter()


@router.get("", response_model=PaginatedResponse[ContactWithAccount])
async def list_contacts(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    account_id: Optional[int] = None,
    is_key_stakeholder: Optional[bool] = None,
    search: Optional[str] = None,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    contact_repo = ContactRepository(pool)
    
    offset = (page - 1) * page_size
    
    contacts = await contact_repo.get_all_with_account(
        org_id=current_user.org_id,
        account_id=account_id,
        is_key_stakeholder=is_key_stakeholder,
        search=search,
        limit=page_size,
        offset=offset
    )
    
    total = await contact_repo.count_filtered(
        org_id=current_user.org_id,
        account_id=account_id,
        is_key_stakeholder=is_key_stakeholder,
        search=search
    )
    
    total_pages = (total + page_size - 1) // page_size
    
    return PaginatedResponse(
        items=[ContactWithAccount(**dict(c)) for c in contacts],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages
    )


@router.post("", response_model=Contact, status_code=status.HTTP_201_CREATED)
async def create_contact(
    contact_data: ContactCreate,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    contact_repo = ContactRepository(pool)
    
    create_data = contact_data.model_dump(exclude_unset=True)
    if "support_level" in create_data and create_data["support_level"]:
        create_data["support_level"] = create_data["support_level"].value
    if "relationship_level" in create_data and create_data["relationship_level"]:
        create_data["relationship_level"] = create_data["relationship_level"].value
    
    contact = await contact_repo.create(
        org_id=current_user.org_id,
        user_id=current_user.id,
        **create_data
    )
    
    return Contact(**dict(contact))


@router.get("/{contact_id}", response_model=ContactWithAccount)
async def get_contact(
    contact_id: int,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    contact_repo = ContactRepository(pool)
    
    contact = await contact_repo.get_with_account(contact_id, current_user.org_id)
    
    if not contact:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Contact not found"
        )
    
    return ContactWithAccount(**dict(contact))


@router.put("/{contact_id}", response_model=Contact)
async def update_contact(
    contact_id: int,
    contact_data: ContactUpdate,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    contact_repo = ContactRepository(pool)
    
    existing = await contact_repo.get_by_id(contact_id, current_user.org_id)
    
    if not existing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Contact not found"
        )
    
    update_data = contact_data.model_dump(exclude_unset=True)
    if "support_level" in update_data and update_data["support_level"]:
        update_data["support_level"] = update_data["support_level"].value
    if "relationship_level" in update_data and update_data["relationship_level"]:
        update_data["relationship_level"] = update_data["relationship_level"].value
    
    contact = await contact_repo.update(
        contact_id=contact_id,
        org_id=current_user.org_id,
        **update_data
    )
    
    return Contact(**dict(contact))


@router.delete("/{contact_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_contact(
    contact_id: int,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    contact_repo = ContactRepository(pool)
    
    existing = await contact_repo.get_by_id(contact_id, current_user.org_id)
    
    if not existing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Contact not found"
        )
    
    await contact_repo.delete(contact_id, current_user.org_id)

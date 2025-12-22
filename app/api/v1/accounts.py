from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
import asyncpg

from ...core.database import get_pool
from ...schemas.account import (
    Account, AccountCreate, AccountUpdate, AccountWithStats
)
from ...schemas.base import PaginatedResponse
from ...schemas.user import User
from ...repositories import AccountRepository
from .deps import get_current_active_user, get_db_pool

router = APIRouter()


@router.get("", response_model=PaginatedResponse[AccountWithStats])
async def list_accounts(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    category_id: Optional[int] = None,
    status: Optional[str] = None,
    is_strategic: Optional[bool] = None,
    search: Optional[str] = None,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    account_repo = AccountRepository(pool)
    
    offset = (page - 1) * page_size
    
    accounts = await account_repo.get_all_with_stats(
        org_id=current_user.org_id,
        user_id=current_user.id if current_user.role == "kam" else None,
        category_id=category_id,
        status=status,
        is_strategic=is_strategic,
        search=search,
        limit=page_size,
        offset=offset
    )
    
    total = await account_repo.count_filtered(
        org_id=current_user.org_id,
        user_id=current_user.id if current_user.role == "kam" else None,
        category_id=category_id,
        status=status,
        is_strategic=is_strategic,
        search=search
    )
    
    total_pages = (total + page_size - 1) // page_size
    
    return PaginatedResponse(
        items=[AccountWithStats(**dict(a)) for a in accounts],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages
    )


@router.post("", response_model=Account, status_code=status.HTTP_201_CREATED)
async def create_account(
    account_data: AccountCreate,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    account_repo = AccountRepository(pool)
    
    account = await account_repo.create(
        org_id=current_user.org_id,
        user_id=current_user.id,
        name=account_data.name,
        cnpj=account_data.cnpj,
        website=account_data.website,
        segment=account_data.segment,
        region=account_data.region,
        city=account_data.city,
        state=account_data.state,
        estimated_revenue=account_data.estimated_revenue,
        employee_count=account_data.employee_count,
        category_id=account_data.category_id,
        status=account_data.status.value if account_data.status else None,
        is_strategic=account_data.is_strategic,
        notes=account_data.notes
    )
    
    return Account(**dict(account))


@router.get("/{account_id}", response_model=AccountWithStats)
async def get_account(
    account_id: int,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    account_repo = AccountRepository(pool)
    
    account = await account_repo.get_with_stats(account_id, current_user.org_id)
    
    if not account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found"
        )
    
    if current_user.role == "kam" and account["user_id"] != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    return AccountWithStats(**dict(account))


@router.put("/{account_id}", response_model=Account)
async def update_account(
    account_id: int,
    account_data: AccountUpdate,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    account_repo = AccountRepository(pool)
    
    existing = await account_repo.get_by_id(account_id, current_user.org_id)
    
    if not existing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found"
        )
    
    if current_user.role == "kam" and existing["user_id"] != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    update_data = account_data.model_dump(exclude_unset=True)
    if "status" in update_data and update_data["status"]:
        update_data["status"] = update_data["status"].value
    
    account = await account_repo.update(
        account_id=account_id,
        org_id=current_user.org_id,
        **update_data
    )
    
    return Account(**dict(account))


@router.delete("/{account_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_account(
    account_id: int,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    account_repo = AccountRepository(pool)
    
    existing = await account_repo.get_by_id(account_id, current_user.org_id)
    
    if not existing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found"
        )
    
    if current_user.role not in ["admin", "gestor"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins and managers can delete accounts"
        )
    
    await account_repo.delete(account_id, current_user.org_id)


@router.get("/{account_id}/contacts")
async def get_account_contacts(
    account_id: int,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    from ...repositories import ContactRepository
    
    account_repo = AccountRepository(pool)
    contact_repo = ContactRepository(pool)
    
    account = await account_repo.get_by_id(account_id, current_user.org_id)
    
    if not account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found"
        )
    
    if current_user.role == "kam" and account["user_id"] != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    contacts = await contact_repo.get_by_account(account_id, current_user.org_id)
    
    return [dict(c) for c in contacts]


@router.get("/{account_id}/opportunities")
async def get_account_opportunities(
    account_id: int,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    from ...repositories import OpportunityRepository
    
    account_repo = AccountRepository(pool)
    opp_repo = OpportunityRepository(pool)
    
    account = await account_repo.get_by_id(account_id, current_user.org_id)
    
    if not account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found"
        )
    
    if current_user.role == "kam" and account["user_id"] != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    opportunities = await opp_repo.get_all_with_details(
        org_id=current_user.org_id,
        account_id=account_id
    )
    
    return [dict(o) for o in opportunities]


@router.get("/{account_id}/activities")
async def get_account_activities(
    account_id: int,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    from ...repositories import ActivityRepository
    
    account_repo = AccountRepository(pool)
    activity_repo = ActivityRepository(pool)
    
    account = await account_repo.get_by_id(account_id, current_user.org_id)
    
    if not account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found"
        )
    
    if current_user.role == "kam" and account["user_id"] != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    activities = await activity_repo.get_all_with_details(
        org_id=current_user.org_id,
        account_id=account_id
    )
    
    return [dict(a) for a in activities]

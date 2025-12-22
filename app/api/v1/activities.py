from typing import Optional
from datetime import date, datetime
from fastapi import APIRouter, Depends, HTTPException, status, Query
import asyncpg

from ...core.database import get_pool
from ...schemas.activity import (
    Activity, ActivityCreate, ActivityUpdate, ActivityWithDetails,
    ActivityComplete, ActivityReschedule, ActivitySummary
)
from ...schemas.base import PaginatedResponse
from ...schemas.user import User
from ...repositories import ActivityRepository
from .deps import get_current_active_user, get_db_pool

router = APIRouter()


@router.get("", response_model=PaginatedResponse[ActivityWithDetails])
async def list_activities(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    account_id: Optional[int] = None,
    status: Optional[str] = None,
    type_id: Optional[int] = None,
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    activity_repo = ActivityRepository(pool)
    
    offset = (page - 1) * page_size
    
    activities = await activity_repo.get_all_with_details(
        org_id=current_user.org_id,
        user_id=current_user.id if current_user.role == "kam" else None,
        account_id=account_id,
        status=status,
        type_id=type_id,
        date_from=date_from,
        date_to=date_to,
        limit=page_size,
        offset=offset
    )
    
    total = await activity_repo.count_filtered(
        org_id=current_user.org_id,
        user_id=current_user.id if current_user.role == "kam" else None,
        account_id=account_id,
        status=status,
        type_id=type_id
    )
    
    total_pages = (total + page_size - 1) // page_size
    
    return PaginatedResponse(
        items=[ActivityWithDetails(**dict(a)) for a in activities],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages
    )


@router.get("/today", response_model=list[ActivityWithDetails])
async def get_today_activities(
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    activity_repo = ActivityRepository(pool)
    
    activities = await activity_repo.get_today_and_overdue(
        org_id=current_user.org_id,
        user_id=current_user.id
    )
    
    return [ActivityWithDetails(**dict(a)) for a in activities]


@router.get("/summary", response_model=ActivitySummary)
async def get_activity_summary(
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    activity_repo = ActivityRepository(pool)
    
    summary = await activity_repo.get_summary(
        org_id=current_user.org_id,
        user_id=current_user.id if current_user.role == "kam" else None
    )
    
    return ActivitySummary(**summary)


@router.post("", response_model=Activity, status_code=status.HTTP_201_CREATED)
async def create_activity(
    activity_data: ActivityCreate,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    activity_repo = ActivityRepository(pool)
    
    activity = await activity_repo.create(
        org_id=current_user.org_id,
        user_id=current_user.id,
        title=activity_data.title,
        account_id=activity_data.account_id,
        opportunity_id=activity_data.opportunity_id,
        contact_id=activity_data.contact_id,
        type_id=activity_data.type_id,
        description=activity_data.description,
        scheduled_at=activity_data.scheduled_at
    )
    
    return Activity(**dict(activity))


@router.get("/{activity_id}", response_model=ActivityWithDetails)
async def get_activity(
    activity_id: int,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    activity_repo = ActivityRepository(pool)
    
    activity = await activity_repo.get_with_details(activity_id, current_user.org_id)
    
    if not activity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Activity not found"
        )
    
    if current_user.role == "kam" and activity["user_id"] != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    return ActivityWithDetails(**dict(activity))


@router.put("/{activity_id}", response_model=Activity)
async def update_activity(
    activity_id: int,
    activity_data: ActivityUpdate,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    activity_repo = ActivityRepository(pool)
    
    existing = await activity_repo.get_by_id(activity_id, current_user.org_id)
    
    if not existing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Activity not found"
        )
    
    if current_user.role == "kam" and existing["user_id"] != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    update_data = activity_data.model_dump(exclude_unset=True)
    if "status" in update_data and update_data["status"]:
        update_data["status"] = update_data["status"].value
    
    activity = await activity_repo.update(
        activity_id=activity_id,
        org_id=current_user.org_id,
        **update_data
    )
    
    return Activity(**dict(activity))


@router.post("/{activity_id}/complete", response_model=Activity)
async def complete_activity(
    activity_id: int,
    complete_data: ActivityComplete = None,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    activity_repo = ActivityRepository(pool)
    
    existing = await activity_repo.get_by_id(activity_id, current_user.org_id)
    
    if not existing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Activity not found"
        )
    
    if current_user.role == "kam" and existing["user_id"] != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    notes = complete_data.notes if complete_data else None
    
    activity = await activity_repo.complete(
        activity_id=activity_id,
        org_id=current_user.org_id,
        notes=notes
    )
    
    return Activity(**dict(activity))


@router.post("/{activity_id}/reschedule", response_model=Activity)
async def reschedule_activity(
    activity_id: int,
    reschedule_data: ActivityReschedule,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    activity_repo = ActivityRepository(pool)
    
    existing = await activity_repo.get_by_id(activity_id, current_user.org_id)
    
    if not existing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Activity not found"
        )
    
    if current_user.role == "kam" and existing["user_id"] != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    activity = await activity_repo.reschedule(
        activity_id=activity_id,
        org_id=current_user.org_id,
        scheduled_at=reschedule_data.scheduled_at,
        notes=reschedule_data.notes
    )
    
    return Activity(**dict(activity))


@router.delete("/{activity_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_activity(
    activity_id: int,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    activity_repo = ActivityRepository(pool)
    
    existing = await activity_repo.get_by_id(activity_id, current_user.org_id)
    
    if not existing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Activity not found"
        )
    
    if current_user.role == "kam" and existing["user_id"] != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    await activity_repo.delete(activity_id, current_user.org_id)

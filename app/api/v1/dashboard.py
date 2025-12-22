from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
import asyncpg

from ...core.database import get_pool
from ...schemas.user import User
from ...repositories import (
    AccountRepository, OpportunityRepository, ActivityRepository
)
from .deps import get_current_active_user, get_db_pool

router = APIRouter()


@router.get("")
async def get_dashboard(
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    account_repo = AccountRepository(pool)
    opp_repo = OpportunityRepository(pool)
    activity_repo = ActivityRepository(pool)
    
    user_id = current_user.id if current_user.role == "kam" else None
    
    strategic_accounts = await account_repo.get_strategic_accounts(
        org_id=current_user.org_id,
        limit=10
    )
    
    pipeline_summary = await opp_repo.get_pipeline_summary(current_user.org_id)
    
    activity_summary = await activity_repo.get_summary(
        org_id=current_user.org_id,
        user_id=user_id
    )
    
    today_activities = await activity_repo.get_today_and_overdue(
        org_id=current_user.org_id,
        user_id=current_user.id
    )
    
    total_accounts = await account_repo.count(current_user.org_id)
    strategic_count = await account_repo.count_filtered(
        org_id=current_user.org_id,
        is_strategic=True
    )
    
    category_a_count = 0
    category_b_count = 0
    category_c_count = 0
    
    total_pipeline_value = sum(s.get("total_value", 0) for s in pipeline_summary)
    
    return {
        "kpis": {
            "total_accounts": total_accounts,
            "strategic_accounts": strategic_count,
            "category_a": category_a_count,
            "category_b": category_b_count,
            "category_c": category_c_count,
            "total_pipeline_value": total_pipeline_value,
            "activities_today": activity_summary.get("today", 0),
            "activities_overdue": activity_summary.get("overdue", 0)
        },
        "pipeline": [dict(s) for s in pipeline_summary],
        "strategic_accounts": [dict(a) for a in strategic_accounts],
        "today_activities": [dict(a) for a in today_activities]
    }


@router.get("/kpis")
async def get_kpis(
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    account_repo = AccountRepository(pool)
    opp_repo = OpportunityRepository(pool)
    activity_repo = ActivityRepository(pool)
    
    user_id = current_user.id if current_user.role == "kam" else None
    
    total_accounts = await account_repo.count(current_user.org_id)
    strategic_count = await account_repo.count_filtered(
        org_id=current_user.org_id,
        is_strategic=True
    )
    
    pipeline_summary = await opp_repo.get_pipeline_summary(current_user.org_id)
    total_pipeline_value = sum(s.get("total_value", 0) for s in pipeline_summary)
    
    activity_summary = await activity_repo.get_summary(
        org_id=current_user.org_id,
        user_id=user_id
    )
    
    return {
        "total_accounts": total_accounts,
        "strategic_accounts": strategic_count,
        "total_pipeline_value": total_pipeline_value,
        "activities_today": activity_summary.get("today", 0),
        "activities_overdue": activity_summary.get("overdue", 0),
        "activities_pending": activity_summary.get("pending", 0),
        "activities_completed": activity_summary.get("completed", 0)
    }


@router.get("/pipeline")
async def get_pipeline(
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    opp_repo = OpportunityRepository(pool)
    
    pipeline_summary = await opp_repo.get_pipeline_summary(current_user.org_id)
    
    return [dict(s) for s in pipeline_summary]


@router.get("/top-accounts")
async def get_top_accounts(
    limit: int = 10,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    account_repo = AccountRepository(pool)
    
    accounts = await account_repo.get_strategic_accounts(
        org_id=current_user.org_id,
        limit=limit
    )
    
    return [dict(a) for a in accounts]

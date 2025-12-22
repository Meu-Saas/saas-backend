from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
import asyncpg

from ...core.database import get_pool
from ...schemas.opportunity import (
    Opportunity, OpportunityCreate, OpportunityUpdate, OpportunityWithDetails,
    PipelineStage, KanbanBoard, KanbanColumn
)
from ...schemas.base import PaginatedResponse
from ...schemas.user import User
from ...repositories import OpportunityRepository, ConfigRepository
from .deps import get_current_active_user, get_db_pool

router = APIRouter()


@router.get("", response_model=PaginatedResponse[OpportunityWithDetails])
async def list_opportunities(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    account_id: Optional[int] = None,
    stage_id: Optional[int] = None,
    search: Optional[str] = None,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    opp_repo = OpportunityRepository(pool)
    
    offset = (page - 1) * page_size
    
    opportunities = await opp_repo.get_all_with_details(
        org_id=current_user.org_id,
        user_id=current_user.id if current_user.role == "kam" else None,
        account_id=account_id,
        stage_id=stage_id,
        search=search,
        limit=page_size,
        offset=offset
    )
    
    total = await opp_repo.count_filtered(
        org_id=current_user.org_id,
        user_id=current_user.id if current_user.role == "kam" else None,
        account_id=account_id,
        stage_id=stage_id,
        search=search
    )
    
    total_pages = (total + page_size - 1) // page_size
    
    return PaginatedResponse(
        items=[OpportunityWithDetails(**dict(o)) for o in opportunities],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages
    )


@router.get("/kanban", response_model=KanbanBoard)
async def get_kanban_board(
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    opp_repo = OpportunityRepository(pool)
    config_repo = ConfigRepository(pool)
    
    stages = await config_repo.get_pipeline_stages(current_user.org_id)
    opportunities = await opp_repo.get_kanban_data(
        org_id=current_user.org_id,
        user_id=current_user.id if current_user.role == "kam" else None
    )
    
    opp_by_stage = {}
    for opp in opportunities:
        stage_id = opp.get("stage_id")
        if stage_id not in opp_by_stage:
            opp_by_stage[stage_id] = []
        opp_by_stage[stage_id].append(OpportunityWithDetails(**dict(opp)))
    
    columns = []
    total_value = 0
    total_count = 0
    
    for stage in stages:
        stage_opps = opp_by_stage.get(stage["id"], [])
        stage_value = sum(o.value or 0 for o in stage_opps)
        stage_count = len(stage_opps)
        
        columns.append(KanbanColumn(
            stage=PipelineStage(**dict(stage)),
            opportunities=stage_opps,
            total_value=stage_value,
            count=stage_count
        ))
        
        total_value += stage_value
        total_count += stage_count
    
    return KanbanBoard(
        columns=columns,
        total_value=total_value,
        total_count=total_count
    )


@router.post("", response_model=Opportunity, status_code=status.HTTP_201_CREATED)
async def create_opportunity(
    opp_data: OpportunityCreate,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    opp_repo = OpportunityRepository(pool)
    
    opportunity = await opp_repo.create(
        org_id=current_user.org_id,
        user_id=current_user.id,
        title=opp_data.title,
        account_id=opp_data.account_id,
        description=opp_data.description,
        value=opp_data.value,
        stage_id=opp_data.stage_id,
        probability=opp_data.probability,
        expected_close_date=opp_data.expected_close_date,
        origin=opp_data.origin,
        notes=opp_data.notes
    )
    
    return Opportunity(**dict(opportunity))


@router.get("/{opportunity_id}", response_model=OpportunityWithDetails)
async def get_opportunity(
    opportunity_id: int,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    opp_repo = OpportunityRepository(pool)
    
    opportunity = await opp_repo.get_with_details(opportunity_id, current_user.org_id)
    
    if not opportunity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Opportunity not found"
        )
    
    if current_user.role == "kam" and opportunity["user_id"] != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    return OpportunityWithDetails(**dict(opportunity))


@router.put("/{opportunity_id}", response_model=Opportunity)
async def update_opportunity(
    opportunity_id: int,
    opp_data: OpportunityUpdate,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    opp_repo = OpportunityRepository(pool)
    
    existing = await opp_repo.get_by_id(opportunity_id, current_user.org_id)
    
    if not existing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Opportunity not found"
        )
    
    if current_user.role == "kam" and existing["user_id"] != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    update_data = opp_data.model_dump(exclude_unset=True)
    
    opportunity = await opp_repo.update(
        opportunity_id=opportunity_id,
        org_id=current_user.org_id,
        **update_data
    )
    
    return Opportunity(**dict(opportunity))


@router.patch("/{opportunity_id}/stage")
async def update_opportunity_stage(
    opportunity_id: int,
    stage_id: int,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    opp_repo = OpportunityRepository(pool)
    
    existing = await opp_repo.get_by_id(opportunity_id, current_user.org_id)
    
    if not existing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Opportunity not found"
        )
    
    if current_user.role == "kam" and existing["user_id"] != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    opportunity = await opp_repo.update_stage(
        opportunity_id=opportunity_id,
        org_id=current_user.org_id,
        new_stage_id=stage_id,
        changed_by=current_user.id
    )
    
    return Opportunity(**dict(opportunity))


@router.delete("/{opportunity_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_opportunity(
    opportunity_id: int,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    opp_repo = OpportunityRepository(pool)
    
    existing = await opp_repo.get_by_id(opportunity_id, current_user.org_id)
    
    if not existing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Opportunity not found"
        )
    
    if current_user.role not in ["admin", "gestor"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins and managers can delete opportunities"
        )
    
    await opp_repo.delete(opportunity_id, current_user.org_id)


@router.get("/{opportunity_id}/history")
async def get_opportunity_history(
    opportunity_id: int,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    opp_repo = OpportunityRepository(pool)
    
    existing = await opp_repo.get_by_id(opportunity_id, current_user.org_id)
    
    if not existing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Opportunity not found"
        )
    
    history = await opp_repo.get_stage_history(opportunity_id, current_user.org_id)
    
    return [dict(h) for h in history]


@router.get("/pipeline/summary")
async def get_pipeline_summary(
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    opp_repo = OpportunityRepository(pool)
    
    summary = await opp_repo.get_pipeline_summary(current_user.org_id)
    
    return [dict(s) for s in summary]

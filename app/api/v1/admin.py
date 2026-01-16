from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
import asyncpg

from ...core.database import get_pool
from ...schemas.account import AccountCategory, AccountCategoryCreate, AccountCategoryUpdate
from ...schemas.opportunity import PipelineStage, PipelineStageCreate, PipelineStageUpdate
from ...schemas.activity import ActivityType, ActivityTypeCreate, ActivityTypeUpdate
from ...schemas.user import User, UserCreate, UserUpdate
from ...repositories import ConfigRepository, UserRepository
from .deps import get_current_active_user, get_db_pool, require_admin, require_admin_or_gestor
from .auth import get_password_hash

router = APIRouter()


@router.get("/account-categories")
async def list_account_categories(
    include_inactive: bool = False,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    config_repo = ConfigRepository(pool)
    categories = await config_repo.get_account_categories(
        current_user.org_id, include_inactive
    )
    return [dict(c) for c in categories]


@router.post("/account-categories", response_model=AccountCategory)
async def create_account_category(
    category_data: AccountCategoryCreate,
    current_user: User = Depends(require_admin),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    config_repo = ConfigRepository(pool)
    category = await config_repo.create_account_category(
        org_id=current_user.org_id,
        name=category_data.name,
        color=category_data.color,
        description=category_data.description,
        sort_order=category_data.sort_order
    )
    return AccountCategory(**dict(category))


@router.put("/account-categories/{category_id}", response_model=AccountCategory)
async def update_account_category(
    category_id: int,
    category_data: AccountCategoryUpdate,
    current_user: User = Depends(require_admin),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    config_repo = ConfigRepository(pool)
    update_data = category_data.model_dump(exclude_unset=True)
    category = await config_repo.update_account_category(
        category_id=category_id,
        org_id=current_user.org_id,
        **update_data
    )
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )
    return AccountCategory(**dict(category))


@router.delete("/account-categories/{category_id}")
async def delete_account_category(
    category_id: int,
    current_user: User = Depends(require_admin),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    config_repo = ConfigRepository(pool)
    deleted = await config_repo.delete_account_category(
        category_id=category_id,
        org_id=current_user.org_id
    )
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )
    return {"message": "Category deleted successfully"}


@router.get("/pipeline-stages")
async def list_pipeline_stages(
    include_inactive: bool = False,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    config_repo = ConfigRepository(pool)
    stages = await config_repo.get_pipeline_stages(
        current_user.org_id, include_inactive
    )
    return [dict(s) for s in stages]


@router.post("/pipeline-stages", response_model=PipelineStage)
async def create_pipeline_stage(
    stage_data: PipelineStageCreate,
    current_user: User = Depends(require_admin),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    config_repo = ConfigRepository(pool)
    stage = await config_repo.create_pipeline_stage(
        org_id=current_user.org_id,
        name=stage_data.name,
        color=stage_data.color,
        probability=stage_data.probability,
        sort_order=stage_data.sort_order
    )
    return PipelineStage(**dict(stage))


@router.put("/pipeline-stages/{stage_id}", response_model=PipelineStage)
async def update_pipeline_stage(
    stage_id: int,
    stage_data: PipelineStageUpdate,
    current_user: User = Depends(require_admin),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    config_repo = ConfigRepository(pool)
    update_data = stage_data.model_dump(exclude_unset=True)
    stage = await config_repo.update_pipeline_stage(
        stage_id=stage_id,
        org_id=current_user.org_id,
        **update_data
    )
    if not stage:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Stage not found"
        )
    return PipelineStage(**dict(stage))


@router.delete("/pipeline-stages/{stage_id}")
async def delete_pipeline_stage(
    stage_id: int,
    current_user: User = Depends(require_admin),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    config_repo = ConfigRepository(pool)
    deleted = await config_repo.delete_pipeline_stage(
        stage_id=stage_id,
        org_id=current_user.org_id
    )
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Stage not found"
        )
    return {"message": "Stage deleted successfully"}


@router.get("/value-zones")
async def list_value_zones(
    include_inactive: bool = False,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    config_repo = ConfigRepository(pool)
    zones = await config_repo.get_value_zones(
        current_user.org_id, include_inactive
    )
    return [dict(z) for z in zones]


@router.delete("/value-zones/{zone_id}")
async def delete_value_zone(
    zone_id: int,
    current_user: User = Depends(require_admin),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    config_repo = ConfigRepository(pool)
    deleted = await config_repo.delete_value_zone(
        zone_id=zone_id,
        org_id=current_user.org_id
    )
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Value zone not found"
        )
    return {"message": "Value zone deleted successfully"}


@router.get("/activity-types")
async def list_activity_types(
    include_inactive: bool = False,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    config_repo = ConfigRepository(pool)
    types = await config_repo.get_activity_types(
        current_user.org_id, include_inactive
    )
    return [dict(t) for t in types]


@router.post("/activity-types", response_model=ActivityType)
async def create_activity_type(
    type_data: ActivityTypeCreate,
    current_user: User = Depends(require_admin),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    config_repo = ConfigRepository(pool)
    activity_type = await config_repo.create_activity_type(
        org_id=current_user.org_id,
        name=type_data.name,
        icon=type_data.icon,
        color=type_data.color,
        sort_order=type_data.sort_order
    )
    return ActivityType(**dict(activity_type))


@router.put("/activity-types/{type_id}", response_model=ActivityType)
async def update_activity_type(
    type_id: int,
    type_data: ActivityTypeUpdate,
    current_user: User = Depends(require_admin),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    config_repo = ConfigRepository(pool)
    update_data = type_data.model_dump(exclude_unset=True)
    activity_type = await config_repo.update_activity_type(
        type_id=type_id,
        org_id=current_user.org_id,
        **update_data
    )
    if not activity_type:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Activity type not found"
        )
    return ActivityType(**dict(activity_type))


@router.delete("/activity-types/{type_id}")
async def delete_activity_type(
    type_id: int,
    current_user: User = Depends(require_admin),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    config_repo = ConfigRepository(pool)
    deleted = await config_repo.delete_activity_type(
        type_id=type_id,
        org_id=current_user.org_id
    )
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Activity type not found"
        )
    return {"message": "Activity type deleted successfully"}


@router.get("/prioritization-criteria")
async def list_prioritization_criteria(
    include_inactive: bool = False,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    config_repo = ConfigRepository(pool)
    criteria = await config_repo.get_prioritization_criteria(
        current_user.org_id, include_inactive
    )
    return [dict(c) for c in criteria]


@router.delete("/prioritization-criteria/{criterion_id}")
async def delete_prioritization_criterion(
    criterion_id: int,
    current_user: User = Depends(require_admin),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    config_repo = ConfigRepository(pool)
    deleted = await config_repo.delete_prioritization_criterion(
        criterion_id=criterion_id,
        org_id=current_user.org_id
    )
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Prioritization criterion not found"
        )
    return {"message": "Prioritization criterion deleted successfully"}


@router.get("/abc-thresholds")
async def get_abc_thresholds(
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    config_repo = ConfigRepository(pool)
    thresholds = await config_repo.get_abc_thresholds(current_user.org_id)
    if not thresholds:
        return {"a_min_score": 80, "b_min_score": 50}
    return dict(thresholds)


@router.put("/abc-thresholds")
async def update_abc_thresholds(
    a_min: float,
    b_min: float,
    current_user: User = Depends(require_admin),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    if a_min <= b_min:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A threshold must be greater than B threshold"
        )
    
    config_repo = ConfigRepository(pool)
    thresholds = await config_repo.update_abc_thresholds(
        org_id=current_user.org_id,
        a_min=a_min,
        b_min=b_min
    )
    return dict(thresholds)


@router.get("/kam-pillars")
async def list_kam_pillars(
    include_inactive: bool = False,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    config_repo = ConfigRepository(pool)
    pillars = await config_repo.get_kam_pillars(
        current_user.org_id, include_inactive
    )
    return [dict(p) for p in pillars]


@router.get("/kam-action-types")
async def list_kam_action_types(
    include_inactive: bool = False,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    config_repo = ConfigRepository(pool)
    action_types = await config_repo.get_kam_action_types(
        current_user.org_id, include_inactive
    )
    return [dict(a) for a in action_types]


@router.get("/users")
async def list_users(
    role: Optional[str] = None,
    is_active: Optional[bool] = None,
    current_user: User = Depends(require_admin_or_gestor),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    user_repo = UserRepository(pool)
    users = await user_repo.get_by_org(
        org_id=current_user.org_id,
        role=role,
        is_active=is_active
    )
    return [
        {
            "id": u["id"],
            "email": u["email"],
            "full_name": u["full_name"],
            "role": u["role"],
            "is_active": u["is_active"],
            "created_at": u["created_at"]
        }
        for u in users
    ]


@router.post("/users")
async def create_user(
    user_data: UserCreate,
    current_user: User = Depends(require_admin),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    user_repo = UserRepository(pool)
    
    existing = await user_repo.get_by_email(user_data.email)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    password_hash = get_password_hash(user_data.password)
    
    user = await user_repo.create(
        email=user_data.email,
        password_hash=password_hash,
        full_name=user_data.full_name,
        org_id=current_user.org_id,
        role=user_data.role.value
    )
    
    return {
        "id": user["id"],
        "email": user["email"],
        "full_name": user["full_name"],
        "role": user["role"],
        "is_active": user["is_active"],
        "created_at": user["created_at"]
    }


@router.put("/users/{user_id}")
async def update_user(
    user_id: int,
    user_data: UserUpdate,
    current_user: User = Depends(require_admin),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    user_repo = UserRepository(pool)
    
    existing = await user_repo.get_by_id(user_id, current_user.org_id)
    if not existing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    update_data = user_data.model_dump(exclude_unset=True)
    if "role" in update_data and update_data["role"]:
        update_data["role"] = update_data["role"].value
    
    user = await user_repo.update(
        user_id=user_id,
        org_id=current_user.org_id,
        **update_data
    )
    
    return {
        "id": user["id"],
        "email": user["email"],
        "full_name": user["full_name"],
        "role": user["role"],
        "is_active": user["is_active"],
        "created_at": user["created_at"]
    }

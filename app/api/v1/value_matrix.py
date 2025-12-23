from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
import asyncpg
from pydantic import BaseModel
from decimal import Decimal

from ...schemas.user import User
from ...repositories import AccountRepository
from .deps import get_current_active_user, get_db_pool

router = APIRouter()


class ValueAttribute(BaseModel):
    id: Optional[int] = None
    name: str
    importance: int
    performance: int
    recommended_action: Optional[str] = None


class ValueAttributeResponse(BaseModel):
    id: int
    name: str
    importance: int
    performance: int
    gap: int
    zone: str
    zone_color: str
    recommended_action: Optional[str] = None


class ValueZone(BaseModel):
    id: int
    name: str
    color: str
    min_importance: int
    min_performance: int
    max_performance: int


class StakeholderValueLink(BaseModel):
    stakeholder_id: int
    attribute_ids: List[int]


@router.get("/zones", response_model=List[ValueZone])
async def get_value_zones(
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    async with pool.acquire() as conn:
        zones = await conn.fetch(
            """
            SELECT id, name, color, min_importance, min_performance, max_performance
            FROM value_zones
            WHERE org_id = $1 AND is_active = TRUE
            ORDER BY sort_order, id
            """,
            current_user.org_id
        )
        
        if not zones:
            return [
                {"id": 1, "name": "Imbativel", "color": "#22C55E", "min_importance": 4, "min_performance": 4, "max_performance": 5},
                {"id": 2, "name": "Competitivo", "color": "#3B82F6", "min_importance": 3, "min_performance": 3, "max_performance": 4},
                {"id": 3, "name": "Vulneravel", "color": "#EF4444", "min_importance": 4, "min_performance": 1, "max_performance": 2},
                {"id": 4, "name": "Irrelevante", "color": "#9CA3AF", "min_importance": 1, "min_performance": 1, "max_performance": 5},
            ]
        
        return [dict(z) for z in zones]


def calculate_zone(importance: int, performance: int) -> tuple:
    if importance >= 4 and performance >= 4:
        return ("Imbativel", "#22C55E")
    elif importance >= 4 and performance <= 2:
        return ("Vulneravel", "#EF4444")
    elif importance >= 3 and performance >= 3:
        return ("Competitivo", "#3B82F6")
    else:
        return ("Irrelevante", "#9CA3AF")


@router.get("/accounts/{account_id}/attributes", response_model=List[ValueAttributeResponse])
async def get_account_value_attributes(
    account_id: int,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    account_repo = AccountRepository(pool)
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
    
    async with pool.acquire() as conn:
        attributes = await conn.fetch(
            """
            SELECT id, name, importance, performance, recommended_action
            FROM value_attributes
            WHERE account_id = $1
            ORDER BY importance DESC, id
            """,
            account_id
        )
        
        result = []
        for attr in attributes:
            importance = attr["importance"]
            performance = attr["performance"]
            gap = importance - performance
            zone, zone_color = calculate_zone(importance, performance)
            
            result.append({
                "id": attr["id"],
                "name": attr["name"],
                "importance": importance,
                "performance": performance,
                "gap": gap,
                "zone": zone,
                "zone_color": zone_color,
                "recommended_action": attr["recommended_action"],
            })
        
        return result


@router.post("/accounts/{account_id}/attributes", response_model=ValueAttributeResponse, status_code=status.HTTP_201_CREATED)
async def create_value_attribute(
    account_id: int,
    attribute: ValueAttribute,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    account_repo = AccountRepository(pool)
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
    
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            """
            INSERT INTO value_attributes (account_id, name, importance, performance, recommended_action)
            VALUES ($1, $2, $3, $4, $5)
            RETURNING id, name, importance, performance, recommended_action
            """,
            account_id, attribute.name, attribute.importance, attribute.performance, attribute.recommended_action
        )
        
        gap = row["importance"] - row["performance"]
        zone, zone_color = calculate_zone(row["importance"], row["performance"])
        
        return {
            "id": row["id"],
            "name": row["name"],
            "importance": row["importance"],
            "performance": row["performance"],
            "gap": gap,
            "zone": zone,
            "zone_color": zone_color,
            "recommended_action": row["recommended_action"],
        }


@router.put("/accounts/{account_id}/attributes/{attribute_id}", response_model=ValueAttributeResponse)
async def update_value_attribute(
    account_id: int,
    attribute_id: int,
    attribute: ValueAttribute,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    account_repo = AccountRepository(pool)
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
    
    async with pool.acquire() as conn:
        existing = await conn.fetchrow(
            "SELECT id FROM value_attributes WHERE id = $1 AND account_id = $2",
            attribute_id, account_id
        )
        
        if not existing:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Attribute not found"
            )
        
        row = await conn.fetchrow(
            """
            UPDATE value_attributes
            SET name = $1, importance = $2, performance = $3, recommended_action = $4, updated_at = NOW()
            WHERE id = $5
            RETURNING id, name, importance, performance, recommended_action
            """,
            attribute.name, attribute.importance, attribute.performance, attribute.recommended_action, attribute_id
        )
        
        gap = row["importance"] - row["performance"]
        zone, zone_color = calculate_zone(row["importance"], row["performance"])
        
        return {
            "id": row["id"],
            "name": row["name"],
            "importance": row["importance"],
            "performance": row["performance"],
            "gap": gap,
            "zone": zone,
            "zone_color": zone_color,
            "recommended_action": row["recommended_action"],
        }


@router.delete("/accounts/{account_id}/attributes/{attribute_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_value_attribute(
    account_id: int,
    attribute_id: int,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    account_repo = AccountRepository(pool)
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
    
    async with pool.acquire() as conn:
        result = await conn.execute(
            "DELETE FROM value_attributes WHERE id = $1 AND account_id = $2",
            attribute_id, account_id
        )
        
        if result == "DELETE 0":
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Attribute not found"
            )


@router.put("/accounts/{account_id}/stakeholders/{stakeholder_id}/attributes")
async def link_stakeholder_attributes(
    account_id: int,
    stakeholder_id: int,
    link: StakeholderValueLink,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    account_repo = AccountRepository(pool)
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
    
    async with pool.acquire() as conn:
        async with conn.transaction():
            await conn.execute(
                "DELETE FROM stakeholder_value_attributes WHERE stakeholder_id = $1",
                stakeholder_id
            )
            
            for attr_id in link.attribute_ids:
                await conn.execute(
                    """
                    INSERT INTO stakeholder_value_attributes (stakeholder_id, attribute_id)
                    VALUES ($1, $2)
                    ON CONFLICT DO NOTHING
                    """,
                    stakeholder_id, attr_id
                )
            
            return {"message": "Attributes linked successfully"}


@router.get("/accounts/{account_id}/stakeholders/{stakeholder_id}/attributes")
async def get_stakeholder_attributes(
    account_id: int,
    stakeholder_id: int,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    account_repo = AccountRepository(pool)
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
    
    async with pool.acquire() as conn:
        attributes = await conn.fetch(
            """
            SELECT va.id, va.name, va.importance, va.performance, va.recommended_action
            FROM value_attributes va
            JOIN stakeholder_value_attributes sva ON va.id = sva.attribute_id
            WHERE sva.stakeholder_id = $1
            ORDER BY va.importance DESC
            """,
            stakeholder_id
        )
        
        result = []
        for attr in attributes:
            importance = attr["importance"]
            performance = attr["performance"]
            gap = importance - performance
            zone, zone_color = calculate_zone(importance, performance)
            
            result.append({
                "id": attr["id"],
                "name": attr["name"],
                "importance": importance,
                "performance": performance,
                "gap": gap,
                "zone": zone,
                "zone_color": zone_color,
                "recommended_action": attr["recommended_action"],
            })
        
        return result

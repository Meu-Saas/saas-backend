from typing import List, Optional
from fastapi import APIRouter, Depends, Query
import asyncpg
from pydantic import BaseModel
from decimal import Decimal
from datetime import datetime, timedelta

from ...schemas.user import User
from .deps import get_current_active_user, get_db_pool

router = APIRouter()


class PipelineStage(BaseModel):
    name: str
    count: int
    value: float
    color: str


class ForecastData(BaseModel):
    month: str
    projected: float
    actual: float
    confidence: int


class ActivityReport(BaseModel):
    kam_name: str
    total_activities: int
    completed: int
    pending: int
    overdue: int


class AccountHealth(BaseModel):
    account_id: int
    account_name: str
    prioritization_score: float
    abc_category: str
    value_gap: int
    risk_count: int
    engagement_score: int
    health_status: str


class ValueStakeholderReport(BaseModel):
    account_id: int
    account_name: str
    stakeholder_count: int
    supporter_percentage: float
    imbativel_count: int
    vulneravel_count: int


class KamPlanExecution(BaseModel):
    account_id: int
    account_name: str
    total_actions: int
    completed_actions: int
    completion_rate: float
    strategic_pillars: int


@router.get("/pipeline", response_model=List[PipelineStage])
async def get_pipeline_report(
    date_range: str = Query("month", description="week, month, quarter, year"),
    kam_id: Optional[int] = None,
    segment: Optional[str] = None,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    date_filter = get_date_filter(date_range)
    
    async with pool.acquire() as conn:
        query = """
            SELECT 
                ps.name,
                ps.color,
                COUNT(o.id) as count,
                COALESCE(SUM(o.value), 0) as value
            FROM pipeline_stages ps
            LEFT JOIN opportunities o ON ps.id = o.stage_id 
                AND o.org_id = $1
                AND o.created_at >= $2
        """
        params = [current_user.org_id, date_filter]
        param_idx = 3
        
        if current_user.role == "kam":
            query += f" AND o.user_id = ${param_idx}"
            params.append(current_user.id)
            param_idx += 1
        elif kam_id:
            query += f" AND o.user_id = ${param_idx}"
            params.append(kam_id)
            param_idx += 1
        
        if segment:
            query += f"""
                AND o.account_id IN (
                    SELECT id FROM accounts WHERE segment = ${param_idx}
                )
            """
            params.append(segment)
            param_idx += 1
        
        query += """
            WHERE ps.org_id = $1
            GROUP BY ps.id, ps.name, ps.color, ps.sort_order
            ORDER BY ps.sort_order
        """
        
        stages = await conn.fetch(query, *params)
        
        return [
            {
                "name": s["name"],
                "count": s["count"],
                "value": float(s["value"]) if isinstance(s["value"], Decimal) else s["value"],
                "color": s["color"] or "#94A3B8",
            }
            for s in stages
        ]


@router.get("/forecast", response_model=List[ForecastData])
async def get_forecast_report(
    months: int = Query(6, description="Number of months to forecast"),
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    async with pool.acquire() as conn:
        result = []
        now = datetime.now()
        
        for i in range(months):
            month_date = now - timedelta(days=30 * (months - 1 - i))
            month_name = month_date.strftime("%b")
            
            is_past = month_date < now
            
            if is_past:
                actual = await conn.fetchval(
                    """
                    SELECT COALESCE(SUM(value), 0)
                    FROM opportunities
                    WHERE org_id = $1
                    AND probability = 100
                    AND EXTRACT(MONTH FROM updated_at) = $2
                    AND EXTRACT(YEAR FROM updated_at) = $3
                    """,
                    current_user.org_id,
                    month_date.month,
                    month_date.year
                )
                actual = float(actual) if isinstance(actual, Decimal) else actual
            else:
                actual = 0
            
            projected = await conn.fetchval(
                """
                SELECT COALESCE(SUM(value * probability / 100), 0)
                FROM opportunities
                WHERE org_id = $1
                AND probability < 100
                AND EXTRACT(MONTH FROM expected_close_date) = $2
                AND EXTRACT(YEAR FROM expected_close_date) = $3
                """,
                current_user.org_id,
                month_date.month,
                month_date.year
            )
            projected = float(projected) if isinstance(projected, Decimal) else projected
            
            confidence = 95 - (i * 10) if i < 6 else 40
            if is_past:
                confidence = 100
            
            result.append({
                "month": month_name,
                "projected": projected or 0,
                "actual": actual or 0,
                "confidence": confidence,
            })
        
        return result


@router.get("/activities", response_model=List[ActivityReport])
async def get_activities_report(
    date_range: str = Query("month", description="week, month, quarter, year"),
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    date_filter = get_date_filter(date_range)
    
    async with pool.acquire() as conn:
        query = """
            SELECT 
                u.id as user_id,
                u.full_name as kam_name,
                COUNT(a.id) as total_activities,
                COUNT(CASE WHEN a.status = 'completed' THEN 1 END) as completed,
                COUNT(CASE WHEN a.status = 'pending' AND (a.scheduled_at IS NULL OR a.scheduled_at >= NOW()) THEN 1 END) as pending,
                COUNT(CASE WHEN a.status = 'pending' AND a.scheduled_at IS NOT NULL AND a.scheduled_at < NOW() THEN 1 END) as overdue
            FROM users u
            LEFT JOIN activities a ON u.id = a.user_id 
                AND a.created_at >= $2
            WHERE u.org_id = $1
            AND u.role IN ('kam', 'admin')
        """
        params = [current_user.org_id, date_filter]
        
        if current_user.role == "kam":
            query += " AND u.id = $3"
            params.append(current_user.id)
        
        query += " GROUP BY u.id, u.full_name ORDER BY total_activities DESC"
        
        reports = await conn.fetch(query, *params)
        
        return [
            {
                "kam_name": r["kam_name"],
                "total_activities": r["total_activities"],
                "completed": r["completed"],
                "pending": r["pending"],
                "overdue": r["overdue"],
            }
            for r in reports
        ]


@router.get("/account-health", response_model=List[AccountHealth])
async def get_account_health_report(
    segment: Optional[str] = None,
    category: Optional[str] = None,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    async with pool.acquire() as conn:
        query = """
            SELECT 
                a.id,
                a.name,
                COALESCE(a.prioritization_score, 0) as prioritization_score,
                (SELECT COUNT(*) FROM kam_risks kr WHERE kr.account_id = a.id) as risk_count,
                (SELECT COUNT(*) FROM value_attributes va WHERE va.account_id = a.id 
                    AND va.importance - va.performance > 2) as value_gap
            FROM accounts a
            WHERE a.org_id = $1
        """
        params = [current_user.org_id]
        param_idx = 2
        
        if current_user.role == "kam":
            query += f" AND a.user_id = ${param_idx}"
            params.append(current_user.id)
            param_idx += 1
        
        if segment:
            query += f" AND a.segment = ${param_idx}"
            params.append(segment)
            param_idx += 1
        
        query += " ORDER BY a.prioritization_score DESC"
        
        accounts = await conn.fetch(query, *params)
        
        result = []
        for a in accounts:
            score = float(a["prioritization_score"]) if isinstance(a["prioritization_score"], Decimal) else a["prioritization_score"]
            
            if score >= 70:
                abc = "A"
            elif score >= 40:
                abc = "B"
            else:
                abc = "C"
            
            risk_count = a["risk_count"]
            value_gap = a["value_gap"]
            
            engagement_score = max(0, 100 - (risk_count * 10) - (value_gap * 5))
            
            if engagement_score >= 70 and risk_count <= 1:
                health_status = "Saudavel"
            elif engagement_score >= 50 or risk_count <= 2:
                health_status = "Atencao"
            else:
                health_status = "Critico"
            
            result.append({
                "account_id": a["id"],
                "account_name": a["name"],
                "prioritization_score": score,
                "abc_category": abc,
                "value_gap": value_gap,
                "risk_count": risk_count,
                "engagement_score": engagement_score,
                "health_status": health_status,
            })
        
        return result


@router.get("/value-stakeholders", response_model=List[ValueStakeholderReport])
async def get_value_stakeholders_report(
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    async with pool.acquire() as conn:
        query = """
            SELECT 
                a.id,
                a.name,
                (SELECT COUNT(*) FROM kam_stakeholders ks WHERE ks.account_id = a.id) as stakeholder_count,
                (SELECT COUNT(*) FROM kam_stakeholders ks WHERE ks.account_id = a.id AND ks.support_level = 'supporter') as supporter_count,
                (SELECT COUNT(*) FROM value_attributes va WHERE va.account_id = a.id 
                    AND va.importance >= 4 AND va.performance >= 4) as imbativel_count,
                (SELECT COUNT(*) FROM value_attributes va WHERE va.account_id = a.id 
                    AND va.importance >= 4 AND va.performance <= 2) as vulneravel_count
            FROM accounts a
            WHERE a.org_id = $1 AND a.is_strategic = TRUE
        """
        params = [current_user.org_id]
        
        if current_user.role == "kam":
            query += " AND a.user_id = $2"
            params.append(current_user.id)
        
        query += " ORDER BY a.name"
        
        accounts = await conn.fetch(query, *params)
        
        return [
            {
                "account_id": a["id"],
                "account_name": a["name"],
                "stakeholder_count": a["stakeholder_count"],
                "supporter_percentage": (a["supporter_count"] / a["stakeholder_count"] * 100) if a["stakeholder_count"] > 0 else 0,
                "imbativel_count": a["imbativel_count"],
                "vulneravel_count": a["vulneravel_count"],
            }
            for a in accounts
        ]


@router.get("/kam-plan-execution", response_model=List[KamPlanExecution])
async def get_kam_plan_execution_report(
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    async with pool.acquire() as conn:
        query = """
            SELECT 
                a.id,
                a.name,
                (SELECT COUNT(*) FROM kam_actions ka WHERE ka.account_id = a.id) as total_actions,
                (SELECT COUNT(*) FROM kam_actions ka WHERE ka.account_id = a.id AND ka.status = 'completed') as completed_actions,
                (SELECT COUNT(*) FROM kam_pillars kp WHERE kp.account_id = a.id AND kp.current_level = 'strategic') as strategic_pillars
            FROM accounts a
            WHERE a.org_id = $1 AND a.is_strategic = TRUE
        """
        params = [current_user.org_id]
        
        if current_user.role == "kam":
            query += " AND a.user_id = $2"
            params.append(current_user.id)
        
        query += " ORDER BY a.name"
        
        accounts = await conn.fetch(query, *params)
        
        return [
            {
                "account_id": a["id"],
                "account_name": a["name"],
                "total_actions": a["total_actions"],
                "completed_actions": a["completed_actions"],
                "completion_rate": (a["completed_actions"] / a["total_actions"] * 100) if a["total_actions"] > 0 else 0,
                "strategic_pillars": a["strategic_pillars"],
            }
            for a in accounts
        ]


def get_date_filter(date_range: str) -> datetime:
    now = datetime.now()
    if date_range == "week":
        return now - timedelta(days=7)
    elif date_range == "month":
        return now - timedelta(days=30)
    elif date_range == "quarter":
        return now - timedelta(days=90)
    elif date_range == "year":
        return now - timedelta(days=365)
    else:
        return now - timedelta(days=30)

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
import asyncpg
from pydantic import BaseModel
from decimal import Decimal

from ...schemas.user import User
from ...repositories import AccountRepository
from .deps import get_current_active_user, get_db_pool

router = APIRouter()


class PrioritizationCriteria(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    weight: float


class AccountScore(BaseModel):
    criteria_id: int
    score: int


class AccountPrioritization(BaseModel):
    account_id: int
    scores: List[AccountScore]


class AccountWithPrioritization(BaseModel):
    id: int
    name: str
    segment: Optional[str] = None
    category_name: Optional[str] = None
    category_color: Optional[str] = None
    kam_name: Optional[str] = None
    total_score: float
    abc_category: str


class ABCThreshold(BaseModel):
    category: str
    min_score: float
    max_score: float
    color: str


DEFAULT_CRITERIA = [
    {"name": "Potencial de Receita", "description": "Potencial de receita da conta", "weight": 25.0, "sort_order": 1},
    {"name": "Alinhamento Estrategico", "description": "Alinhamento com a estrategia da empresa", "weight": 20.0, "sort_order": 2},
    {"name": "Relacionamento", "description": "Qualidade do relacionamento com o cliente", "weight": 20.0, "sort_order": 3},
    {"name": "Wallet Share", "description": "Participacao no orcamento do cliente", "weight": 15.0, "sort_order": 4},
    {"name": "Risco de Churn", "description": "Risco de perda da conta (invertido)", "weight": 10.0, "sort_order": 5},
    {"name": "Complexidade", "description": "Complexidade da operacao", "weight": 10.0, "sort_order": 6},
]


@router.get("/criteria", response_model=List[PrioritizationCriteria])
async def get_criteria(
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    async with pool.acquire() as conn:
        criteria = await conn.fetch(
            """
            SELECT id, name, description, weight
            FROM prioritization_criteria
            WHERE org_id = $1 AND is_active = TRUE
            ORDER BY sort_order, id
            """,
            current_user.org_id
        )

        if not criteria:
            for c in DEFAULT_CRITERIA:
                await conn.execute(
                    """
                    INSERT INTO prioritization_criteria (org_id, name, description, weight, sort_order, is_active)
                    VALUES ($1, $2, $3, $4, $5, TRUE)
                    """,
                    current_user.org_id, c["name"], c["description"], c["weight"], c["sort_order"]
                )
            criteria = await conn.fetch(
                """
                SELECT id, name, description, weight
                FROM prioritization_criteria
                WHERE org_id = $1 AND is_active = TRUE
                ORDER BY sort_order, id
                """,
                current_user.org_id
            )

        return [dict(c) for c in criteria]


@router.get("/thresholds", response_model=List[ABCThreshold])
async def get_thresholds(
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    async with pool.acquire() as conn:
        thresholds = await conn.fetch(
            """
            SELECT category, min_score, max_score, color
            FROM abc_thresholds
            WHERE org_id = $1
            ORDER BY min_score DESC
            """,
            current_user.org_id
        )
        
        if not thresholds:
            return [
                {"category": "A", "min_score": 70, "max_score": 100, "color": "#22C55E"},
                {"category": "B", "min_score": 40, "max_score": 69, "color": "#EAB308"},
                {"category": "C", "min_score": 0, "max_score": 39, "color": "#EF4444"},
            ]
        
        return [dict(t) for t in thresholds]


@router.get("/accounts", response_model=List[AccountWithPrioritization])
async def get_accounts_with_prioritization(
    segment: Optional[str] = None,
    abc_category: Optional[str] = None,
    min_score: Optional[float] = None,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    async with pool.acquire() as conn:
        query = """
            SELECT 
                a.id,
                a.name,
                a.segment,
                ac.name as category_name,
                ac.color as category_color,
                u.full_name as kam_name,
                COALESCE(a.prioritization_score, 0) as total_score
            FROM accounts a
            LEFT JOIN account_categories ac ON a.category_id = ac.id
            LEFT JOIN users u ON a.user_id = u.id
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
        
        if min_score is not None:
            query += f" AND COALESCE(a.prioritization_score, 0) >= ${param_idx}"
            params.append(min_score)
            param_idx += 1
        
        query += " ORDER BY COALESCE(a.prioritization_score, 0) DESC"
        
        accounts = await conn.fetch(query, *params)
        
        thresholds = await conn.fetch(
            "SELECT category, min_score, max_score FROM abc_thresholds WHERE org_id = $1",
            current_user.org_id
        )
        
        if not thresholds:
            thresholds = [
                {"category": "A", "min_score": 70, "max_score": 100},
                {"category": "B", "min_score": 40, "max_score": 69},
                {"category": "C", "min_score": 0, "max_score": 39},
            ]
        
        def get_abc_category(score: float) -> str:
            for t in thresholds:
                min_s = float(t["min_score"]) if isinstance(t["min_score"], Decimal) else t["min_score"]
                max_s = float(t["max_score"]) if isinstance(t["max_score"], Decimal) else t["max_score"]
                if min_s <= score <= max_s:
                    return t["category"]
            return "C"
        
        result = []
        for a in accounts:
            score = float(a["total_score"]) if isinstance(a["total_score"], Decimal) else a["total_score"]
            abc = get_abc_category(score)
            
            if abc_category and abc != abc_category:
                continue
            
            result.append({
                "id": a["id"],
                "name": a["name"],
                "segment": a["segment"],
                "category_name": a["category_name"],
                "category_color": a["category_color"],
                "kam_name": a["kam_name"],
                "total_score": score,
                "abc_category": abc,
            })
        
        return result


@router.get("/accounts/{account_id}/scores")
async def get_account_scores(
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
        scores = await conn.fetch(
            """
            SELECT 
                pc.id as criteria_id,
                pc.name as criteria_name,
                pc.weight,
                COALESCE(aps.score, 0) as score
            FROM prioritization_criteria pc
            LEFT JOIN account_prioritization_scores aps 
                ON pc.id = aps.criteria_id AND aps.account_id = $1
            WHERE pc.org_id = $2 AND pc.is_active = TRUE
            ORDER BY pc.sort_order, pc.id
            """,
            account_id, current_user.org_id
        )
        
        return [dict(s) for s in scores]


@router.put("/accounts/{account_id}/scores")
async def update_account_scores(
    account_id: int,
    prioritization: AccountPrioritization,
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
                "DELETE FROM account_prioritization_scores WHERE account_id = $1",
                account_id
            )
            
            total_weighted_score = 0
            
            for score_data in prioritization.scores:
                criterion = await conn.fetchrow(
                    "SELECT weight FROM prioritization_criteria WHERE id = $1 AND org_id = $2",
                    score_data.criteria_id, current_user.org_id
                )
                
                if criterion:
                    weight = float(criterion["weight"]) if isinstance(criterion["weight"], Decimal) else criterion["weight"]
                    weighted_score = (score_data.score / 5) * weight
                    total_weighted_score += weighted_score
                    
                    await conn.execute(
                        """
                        INSERT INTO account_prioritization_scores (account_id, criteria_id, score)
                        VALUES ($1, $2, $3)
                        """,
                        account_id, score_data.criteria_id, score_data.score
                    )
            
            await conn.execute(
                "UPDATE accounts SET prioritization_score = $1, updated_at = NOW() WHERE id = $2",
                total_weighted_score, account_id
            )
            
            return {
                "account_id": account_id,
                "total_score": round(total_weighted_score, 2),
                "message": "Scores updated successfully"
            }

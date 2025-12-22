from typing import Optional, List, Dict, Any
import asyncpg
from .base import BaseRepository


class OpportunityRepository(BaseRepository):
    @property
    def table_name(self) -> str:
        return "opportunities"
    
    async def create(
        self,
        org_id: int,
        user_id: int,
        title: str,
        account_id: int,
        **kwargs
    ) -> Optional[Dict[str, Any]]:
        fields = ["org_id", "user_id", "title", "account_id"]
        values = [org_id, user_id, title, account_id]
        
        allowed_fields = {
            "description", "value", "stage_id", "probability",
            "expected_close_date", "origin", "notes"
        }
        
        for field, value in kwargs.items():
            if field in allowed_fields and value is not None:
                fields.append(field)
                values.append(value)
        
        placeholders = [f"${i+1}" for i in range(len(values))]
        
        async with self.pool.acquire() as conn:
            return await conn.fetchrow(
                f"""
                INSERT INTO opportunities ({', '.join(fields)})
                VALUES ({', '.join(placeholders)})
                RETURNING *
                """,
                *values
            )
    
    async def update(
        self,
        opportunity_id: int,
        org_id: int,
        **kwargs
    ) -> Optional[Dict[str, Any]]:
        if not kwargs:
            return await self.get_by_id(opportunity_id, org_id)
        
        allowed_fields = {
            "title", "account_id", "description", "value", "stage_id",
            "probability", "expected_close_date", "origin", "notes"
        }
        
        update_fields = []
        values = []
        param_count = 1
        
        for field, value in kwargs.items():
            if field in allowed_fields:
                update_fields.append(f"{field} = ${param_count}")
                values.append(value)
                param_count += 1
        
        if not update_fields:
            return await self.get_by_id(opportunity_id, org_id)
        
        values.extend([opportunity_id, org_id])
        
        async with self.pool.acquire() as conn:
            return await conn.fetchrow(
                f"""
                UPDATE opportunities 
                SET {', '.join(update_fields)}, updated_at = CURRENT_TIMESTAMP
                WHERE id = ${param_count} AND org_id = ${param_count + 1}
                RETURNING *
                """,
                *values
            )
    
    async def update_stage(
        self,
        opportunity_id: int,
        org_id: int,
        new_stage_id: int,
        changed_by: int
    ) -> Optional[Dict[str, Any]]:
        async with self.pool.acquire() as conn:
            async with conn.transaction():
                old_opp = await conn.fetchrow(
                    "SELECT stage_id FROM opportunities WHERE id = $1 AND org_id = $2",
                    opportunity_id, org_id
                )
                
                if not old_opp:
                    return None
                
                old_stage_id = old_opp['stage_id']
                
                updated = await conn.fetchrow(
                    """
                    UPDATE opportunities 
                    SET stage_id = $1, updated_at = CURRENT_TIMESTAMP
                    WHERE id = $2 AND org_id = $3
                    RETURNING *
                    """,
                    new_stage_id, opportunity_id, org_id
                )
                
                await conn.execute(
                    """
                    INSERT INTO opportunity_stage_history 
                    (opportunity_id, from_stage_id, to_stage_id, changed_by)
                    VALUES ($1, $2, $3, $4)
                    """,
                    opportunity_id, old_stage_id, new_stage_id, changed_by
                )
                
                return updated
    
    async def get_with_details(self, opportunity_id: int, org_id: int) -> Optional[Dict[str, Any]]:
        async with self.pool.acquire() as conn:
            return await conn.fetchrow(
                """
                SELECT o.*, 
                       a.name as account_name,
                       s.name as stage_name,
                       s.color as stage_color,
                       u.full_name as kam_name
                FROM opportunities o
                LEFT JOIN accounts a ON o.account_id = a.id
                LEFT JOIN pipeline_stages s ON o.stage_id = s.id
                LEFT JOIN users u ON o.user_id = u.id
                WHERE o.id = $1 AND o.org_id = $2
                """,
                opportunity_id, org_id
            )
    
    async def get_all_with_details(
        self,
        org_id: int,
        user_id: Optional[int] = None,
        account_id: Optional[int] = None,
        stage_id: Optional[int] = None,
        search: Optional[str] = None,
        limit: int = 100,
        offset: int = 0
    ) -> List[Dict[str, Any]]:
        conditions = ["o.org_id = $1"]
        values = [org_id]
        param_count = 2
        
        if user_id is not None:
            conditions.append(f"o.user_id = ${param_count}")
            values.append(user_id)
            param_count += 1
        
        if account_id is not None:
            conditions.append(f"o.account_id = ${param_count}")
            values.append(account_id)
            param_count += 1
        
        if stage_id is not None:
            conditions.append(f"o.stage_id = ${param_count}")
            values.append(stage_id)
            param_count += 1
        
        if search:
            conditions.append(f"(o.title ILIKE ${param_count} OR a.name ILIKE ${param_count})")
            values.append(f"%{search}%")
            param_count += 1
        
        values.extend([limit, offset])
        
        async with self.pool.acquire() as conn:
            return await conn.fetch(
                f"""
                SELECT o.*, 
                       a.name as account_name,
                       s.name as stage_name,
                       s.color as stage_color,
                       u.full_name as kam_name
                FROM opportunities o
                LEFT JOIN accounts a ON o.account_id = a.id
                LEFT JOIN pipeline_stages s ON o.stage_id = s.id
                LEFT JOIN users u ON o.user_id = u.id
                WHERE {' AND '.join(conditions)}
                ORDER BY o.expected_close_date ASC NULLS LAST, o.value DESC NULLS LAST
                LIMIT ${param_count} OFFSET ${param_count + 1}
                """,
                *values
            )
    
    async def get_kanban_data(self, org_id: int, user_id: Optional[int] = None) -> List[Dict[str, Any]]:
        conditions = ["o.org_id = $1"]
        values = [org_id]
        
        if user_id is not None:
            conditions.append("o.user_id = $2")
            values.append(user_id)
        
        async with self.pool.acquire() as conn:
            return await conn.fetch(
                f"""
                SELECT o.*, 
                       a.name as account_name,
                       s.name as stage_name,
                       s.color as stage_color,
                       s.sort_order as stage_order,
                       u.full_name as kam_name
                FROM opportunities o
                LEFT JOIN accounts a ON o.account_id = a.id
                LEFT JOIN pipeline_stages s ON o.stage_id = s.id
                LEFT JOIN users u ON o.user_id = u.id
                WHERE {' AND '.join(conditions)}
                ORDER BY s.sort_order ASC, o.value DESC NULLS LAST
                """,
                *values
            )
    
    async def get_stage_history(self, opportunity_id: int, org_id: int) -> List[Dict[str, Any]]:
        async with self.pool.acquire() as conn:
            return await conn.fetch(
                """
                SELECT h.*,
                       fs.name as from_stage_name,
                       ts.name as to_stage_name,
                       u.full_name as changed_by_name
                FROM opportunity_stage_history h
                LEFT JOIN pipeline_stages fs ON h.from_stage_id = fs.id
                LEFT JOIN pipeline_stages ts ON h.to_stage_id = ts.id
                LEFT JOIN users u ON h.changed_by = u.id
                JOIN opportunities o ON h.opportunity_id = o.id
                WHERE h.opportunity_id = $1 AND o.org_id = $2
                ORDER BY h.changed_at DESC
                """,
                opportunity_id, org_id
            )
    
    async def get_pipeline_summary(self, org_id: int) -> List[Dict[str, Any]]:
        async with self.pool.acquire() as conn:
            return await conn.fetch(
                """
                SELECT 
                    s.id as stage_id,
                    s.name as stage_name,
                    s.color as stage_color,
                    s.sort_order,
                    COUNT(o.id) as count,
                    COALESCE(SUM(o.value), 0) as total_value
                FROM pipeline_stages s
                LEFT JOIN opportunities o ON s.id = o.stage_id AND o.org_id = s.org_id
                WHERE s.org_id = $1 AND s.is_active = true
                GROUP BY s.id, s.name, s.color, s.sort_order
                ORDER BY s.sort_order ASC
                """,
                org_id
            )
    
    async def count_filtered(
        self,
        org_id: int,
        user_id: Optional[int] = None,
        account_id: Optional[int] = None,
        stage_id: Optional[int] = None,
        search: Optional[str] = None
    ) -> int:
        conditions = ["o.org_id = $1"]
        values = [org_id]
        param_count = 2
        
        if user_id is not None:
            conditions.append(f"o.user_id = ${param_count}")
            values.append(user_id)
            param_count += 1
        
        if account_id is not None:
            conditions.append(f"o.account_id = ${param_count}")
            values.append(account_id)
            param_count += 1
        
        if stage_id is not None:
            conditions.append(f"o.stage_id = ${param_count}")
            values.append(stage_id)
            param_count += 1
        
        if search:
            conditions.append(f"(o.title ILIKE ${param_count})")
            values.append(f"%{search}%")
            param_count += 1
        
        async with self.pool.acquire() as conn:
            return await conn.fetchval(
                f"""
                SELECT COUNT(*) FROM opportunities o
                WHERE {' AND '.join(conditions)}
                """,
                *values
            )

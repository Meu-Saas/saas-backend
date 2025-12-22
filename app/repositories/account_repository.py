from typing import Optional, List, Dict, Any
import asyncpg
from .base import BaseRepository


class AccountRepository(BaseRepository):
    @property
    def table_name(self) -> str:
        return "accounts"
    
    async def create(
        self,
        org_id: int,
        user_id: int,
        name: str,
        **kwargs
    ) -> Optional[Dict[str, Any]]:
        fields = ["org_id", "user_id", "name"]
        values = [org_id, user_id, name]
        
        allowed_fields = {
            "cnpj", "website", "segment", "region", "city", "state",
            "estimated_revenue", "employee_count", "category_id", "status",
            "is_strategic", "notes"
        }
        
        for field, value in kwargs.items():
            if field in allowed_fields and value is not None:
                fields.append(field)
                values.append(value)
        
        placeholders = [f"${i+1}" for i in range(len(values))]
        
        async with self.pool.acquire() as conn:
            return await conn.fetchrow(
                f"""
                INSERT INTO accounts ({', '.join(fields)})
                VALUES ({', '.join(placeholders)})
                RETURNING *
                """,
                *values
            )
    
    async def update(
        self,
        account_id: int,
        org_id: int,
        **kwargs
    ) -> Optional[Dict[str, Any]]:
        if not kwargs:
            return await self.get_by_id(account_id, org_id)
        
        allowed_fields = {
            "name", "cnpj", "website", "segment", "region", "city", "state",
            "estimated_revenue", "employee_count", "category_id", "status",
            "is_strategic", "notes", "prioritization_score"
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
            return await self.get_by_id(account_id, org_id)
        
        values.extend([account_id, org_id])
        
        async with self.pool.acquire() as conn:
            return await conn.fetchrow(
                f"""
                UPDATE accounts 
                SET {', '.join(update_fields)}, updated_at = CURRENT_TIMESTAMP
                WHERE id = ${param_count} AND org_id = ${param_count + 1}
                RETURNING *
                """,
                *values
            )
    
    async def get_with_category(self, account_id: int, org_id: int) -> Optional[Dict[str, Any]]:
        async with self.pool.acquire() as conn:
            return await conn.fetchrow(
                """
                SELECT a.*, 
                       c.name as category_name, 
                       c.color as category_color
                FROM accounts a
                LEFT JOIN account_categories c ON a.category_id = c.id
                WHERE a.id = $1 AND a.org_id = $2
                """,
                account_id, org_id
            )
    
    async def get_with_stats(self, account_id: int, org_id: int) -> Optional[Dict[str, Any]]:
        async with self.pool.acquire() as conn:
            return await conn.fetchrow(
                """
                SELECT a.*, 
                       c.name as category_name, 
                       c.color as category_color,
                       u.full_name as kam_name,
                       (SELECT COUNT(*) FROM contacts WHERE account_id = a.id) as contact_count,
                       (SELECT COUNT(*) FROM opportunities WHERE account_id = a.id) as opportunity_count,
                       (SELECT COALESCE(SUM(value), 0) FROM opportunities WHERE account_id = a.id) as opportunity_value,
                       (SELECT MAX(interaction_date) FROM interaction_history WHERE account_id = a.id) as last_interaction_date
                FROM accounts a
                LEFT JOIN account_categories c ON a.category_id = c.id
                LEFT JOIN users u ON a.user_id = u.id
                WHERE a.id = $1 AND a.org_id = $2
                """,
                account_id, org_id
            )
    
    async def get_all_with_stats(
        self,
        org_id: int,
        user_id: Optional[int] = None,
        category_id: Optional[int] = None,
        status: Optional[str] = None,
        is_strategic: Optional[bool] = None,
        search: Optional[str] = None,
        limit: int = 100,
        offset: int = 0
    ) -> List[Dict[str, Any]]:
        conditions = ["a.org_id = $1"]
        values = [org_id]
        param_count = 2
        
        if user_id is not None:
            conditions.append(f"a.user_id = ${param_count}")
            values.append(user_id)
            param_count += 1
        
        if category_id is not None:
            conditions.append(f"a.category_id = ${param_count}")
            values.append(category_id)
            param_count += 1
        
        if status is not None:
            conditions.append(f"a.status = ${param_count}")
            values.append(status)
            param_count += 1
        
        if is_strategic is not None:
            conditions.append(f"a.is_strategic = ${param_count}")
            values.append(is_strategic)
            param_count += 1
        
        if search:
            conditions.append(f"(a.name ILIKE ${param_count} OR a.segment ILIKE ${param_count})")
            values.append(f"%{search}%")
            param_count += 1
        
        values.extend([limit, offset])
        
        async with self.pool.acquire() as conn:
            return await conn.fetch(
                f"""
                SELECT a.*, 
                       c.name as category_name, 
                       c.color as category_color,
                       u.full_name as kam_name,
                       (SELECT COUNT(*) FROM contacts WHERE account_id = a.id) as contact_count,
                       (SELECT COUNT(*) FROM opportunities WHERE account_id = a.id) as opportunity_count,
                       (SELECT COALESCE(SUM(value), 0) FROM opportunities WHERE account_id = a.id) as opportunity_value,
                       (SELECT MAX(interaction_date) FROM interaction_history WHERE account_id = a.id) as last_interaction_date
                FROM accounts a
                LEFT JOIN account_categories c ON a.category_id = c.id
                LEFT JOIN users u ON a.user_id = u.id
                WHERE {' AND '.join(conditions)}
                ORDER BY a.prioritization_score DESC, a.name ASC
                LIMIT ${param_count} OFFSET ${param_count + 1}
                """,
                *values
            )
    
    async def count_filtered(
        self,
        org_id: int,
        user_id: Optional[int] = None,
        category_id: Optional[int] = None,
        status: Optional[str] = None,
        is_strategic: Optional[bool] = None,
        search: Optional[str] = None
    ) -> int:
        conditions = ["org_id = $1"]
        values = [org_id]
        param_count = 2
        
        if user_id is not None:
            conditions.append(f"user_id = ${param_count}")
            values.append(user_id)
            param_count += 1
        
        if category_id is not None:
            conditions.append(f"category_id = ${param_count}")
            values.append(category_id)
            param_count += 1
        
        if status is not None:
            conditions.append(f"status = ${param_count}")
            values.append(status)
            param_count += 1
        
        if is_strategic is not None:
            conditions.append(f"is_strategic = ${param_count}")
            values.append(is_strategic)
            param_count += 1
        
        if search:
            conditions.append(f"(name ILIKE ${param_count} OR segment ILIKE ${param_count})")
            values.append(f"%{search}%")
            param_count += 1
        
        async with self.pool.acquire() as conn:
            return await conn.fetchval(
                f"SELECT COUNT(*) FROM accounts WHERE {' AND '.join(conditions)}",
                *values
            )
    
    async def get_strategic_accounts(self, org_id: int, limit: int = 10) -> List[Dict[str, Any]]:
        async with self.pool.acquire() as conn:
            return await conn.fetch(
                """
                SELECT a.*, 
                       c.name as category_name, 
                       c.color as category_color,
                       u.full_name as kam_name
                FROM accounts a
                LEFT JOIN account_categories c ON a.category_id = c.id
                LEFT JOIN users u ON a.user_id = u.id
                WHERE a.org_id = $1 AND a.is_strategic = true
                ORDER BY a.prioritization_score DESC
                LIMIT $2
                """,
                org_id, limit
            )

from typing import Optional, List, Dict, Any
import asyncpg
from .base import BaseRepository


class ContactRepository(BaseRepository):
    @property
    def table_name(self) -> str:
        return "contacts"
    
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
            "account_id", "role", "department", "email", "phone", "mobile",
            "linkedin_url", "is_key_stakeholder", "power_level", "support_level",
            "relationship_level", "manager_id", "show_in_orgchart",
            "engagement_objective", "engagement_strategy", "notes"
        }
        
        for field, value in kwargs.items():
            if field in allowed_fields and value is not None:
                fields.append(field)
                values.append(value)
        
        placeholders = [f"${i+1}" for i in range(len(values))]
        
        async with self.pool.acquire() as conn:
            return await conn.fetchrow(
                f"""
                INSERT INTO contacts ({', '.join(fields)})
                VALUES ({', '.join(placeholders)})
                RETURNING *
                """,
                *values
            )
    
    async def update(
        self,
        contact_id: int,
        org_id: int,
        **kwargs
    ) -> Optional[Dict[str, Any]]:
        if not kwargs:
            return await self.get_by_id(contact_id, org_id)
        
        allowed_fields = {
            "name", "account_id", "role", "department", "email", "phone", "mobile",
            "linkedin_url", "is_key_stakeholder", "power_level", "support_level",
            "relationship_level", "manager_id", "show_in_orgchart",
            "engagement_objective", "engagement_strategy", "notes"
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
            return await self.get_by_id(contact_id, org_id)
        
        values.extend([contact_id, org_id])
        
        async with self.pool.acquire() as conn:
            return await conn.fetchrow(
                f"""
                UPDATE contacts 
                SET {', '.join(update_fields)}, updated_at = CURRENT_TIMESTAMP
                WHERE id = ${param_count} AND org_id = ${param_count + 1}
                RETURNING *
                """,
                *values
            )
    
    async def get_with_account(self, contact_id: int, org_id: int) -> Optional[Dict[str, Any]]:
        async with self.pool.acquire() as conn:
            return await conn.fetchrow(
                """
                SELECT c.*, a.name as account_name
                FROM contacts c
                LEFT JOIN accounts a ON c.account_id = a.id
                WHERE c.id = $1 AND c.org_id = $2
                """,
                contact_id, org_id
            )
    
    async def get_all_with_account(
        self,
        org_id: int,
        account_id: Optional[int] = None,
        is_key_stakeholder: Optional[bool] = None,
        search: Optional[str] = None,
        limit: int = 100,
        offset: int = 0
    ) -> List[Dict[str, Any]]:
        conditions = ["c.org_id = $1"]
        values = [org_id]
        param_count = 2
        
        if account_id is not None:
            conditions.append(f"c.account_id = ${param_count}")
            values.append(account_id)
            param_count += 1
        
        if is_key_stakeholder is not None:
            conditions.append(f"c.is_key_stakeholder = ${param_count}")
            values.append(is_key_stakeholder)
            param_count += 1
        
        if search:
            conditions.append(f"(c.name ILIKE ${param_count} OR c.email ILIKE ${param_count} OR c.role ILIKE ${param_count})")
            values.append(f"%{search}%")
            param_count += 1
        
        values.extend([limit, offset])
        
        async with self.pool.acquire() as conn:
            return await conn.fetch(
                f"""
                SELECT c.*, a.name as account_name
                FROM contacts c
                LEFT JOIN accounts a ON c.account_id = a.id
                WHERE {' AND '.join(conditions)}
                ORDER BY c.name ASC
                LIMIT ${param_count} OFFSET ${param_count + 1}
                """,
                *values
            )
    
    async def count_filtered(
        self,
        org_id: int,
        account_id: Optional[int] = None,
        is_key_stakeholder: Optional[bool] = None,
        search: Optional[str] = None
    ) -> int:
        conditions = ["org_id = $1"]
        values = [org_id]
        param_count = 2
        
        if account_id is not None:
            conditions.append(f"account_id = ${param_count}")
            values.append(account_id)
            param_count += 1
        
        if is_key_stakeholder is not None:
            conditions.append(f"is_key_stakeholder = ${param_count}")
            values.append(is_key_stakeholder)
            param_count += 1
        
        if search:
            conditions.append(f"(name ILIKE ${param_count} OR email ILIKE ${param_count} OR role ILIKE ${param_count})")
            values.append(f"%{search}%")
            param_count += 1
        
        async with self.pool.acquire() as conn:
            return await conn.fetchval(
                f"SELECT COUNT(*) FROM contacts WHERE {' AND '.join(conditions)}",
                *values
            )
    
    async def get_by_account(self, account_id: int, org_id: int) -> List[Dict[str, Any]]:
        async with self.pool.acquire() as conn:
            return await conn.fetch(
                """
                SELECT * FROM contacts 
                WHERE account_id = $1 AND org_id = $2
                ORDER BY is_key_stakeholder DESC, name ASC
                """,
                account_id, org_id
            )
    
    async def get_for_orgchart(self, account_id: int, org_id: int) -> List[Dict[str, Any]]:
        async with self.pool.acquire() as conn:
            return await conn.fetch(
                """
                SELECT id, name, role, department, power_level, support_level, 
                       relationship_level, manager_id
                FROM contacts 
                WHERE account_id = $1 AND org_id = $2 AND show_in_orgchart = true
                ORDER BY power_level DESC NULLS LAST, name ASC
                """,
                account_id, org_id
            )

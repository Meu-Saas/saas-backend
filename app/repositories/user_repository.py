from typing import Optional, List, Dict, Any
import asyncpg
from .base import BaseRepository


class UserRepository(BaseRepository):
    @property
    def table_name(self) -> str:
        return "users"
    
    async def get_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        async with self.pool.acquire() as conn:
            return await conn.fetchrow(
                "SELECT * FROM users WHERE email = $1",
                email
            )
    
    async def get_by_email_and_org(self, email: str, org_id: int) -> Optional[Dict[str, Any]]:
        async with self.pool.acquire() as conn:
            return await conn.fetchrow(
                "SELECT * FROM users WHERE email = $1 AND org_id = $2",
                email, org_id
            )
    
    async def get_with_org(self, user_id: int) -> Optional[Dict[str, Any]]:
        async with self.pool.acquire() as conn:
            return await conn.fetchrow(
                """
                SELECT u.*, o.name as org_name, o.slug as org_slug
                FROM users u
                LEFT JOIN organizations o ON u.org_id = o.id
                WHERE u.id = $1
                """,
                user_id
            )
    
    async def create(
        self,
        email: str,
        password_hash: str,
        full_name: str,
        org_id: int,
        role: str = "kam"
    ) -> Optional[Dict[str, Any]]:
        async with self.pool.acquire() as conn:
            return await conn.fetchrow(
                """
                INSERT INTO users (email, password_hash, full_name, org_id, role)
                VALUES ($1, $2, $3, $4, $5)
                RETURNING *
                """,
                email, password_hash, full_name, org_id, role
            )
    
    async def update(
        self,
        user_id: int,
        org_id: int,
        **kwargs
    ) -> Optional[Dict[str, Any]]:
        if not kwargs:
            return await self.get_by_id(user_id, org_id)
        
        allowed_fields = {
            "email", "full_name", "role", "is_active", 
            "avatar_url", "phone", "password_hash"
        }
        
        update_fields = []
        values = []
        param_count = 1
        
        for field, value in kwargs.items():
            if field in allowed_fields and value is not None:
                update_fields.append(f"{field} = ${param_count}")
                values.append(value)
                param_count += 1
        
        if not update_fields:
            return await self.get_by_id(user_id, org_id)
        
        values.extend([user_id, org_id])
        
        async with self.pool.acquire() as conn:
            return await conn.fetchrow(
                f"""
                UPDATE users 
                SET {', '.join(update_fields)}, updated_at = CURRENT_TIMESTAMP
                WHERE id = ${param_count} AND org_id = ${param_count + 1}
                RETURNING *
                """,
                *values
            )
    
    async def update_password(self, user_id: int, password_hash: str) -> bool:
        async with self.pool.acquire() as conn:
            result = await conn.execute(
                """
                UPDATE users 
                SET password_hash = $1, updated_at = CURRENT_TIMESTAMP
                WHERE id = $2
                """,
                password_hash, user_id
            )
            return result != "UPDATE 0"
    
    async def get_by_org(
        self,
        org_id: int,
        role: Optional[str] = None,
        is_active: Optional[bool] = None,
        limit: int = 100,
        offset: int = 0
    ) -> List[Dict[str, Any]]:
        conditions = ["org_id = $1"]
        values = [org_id]
        param_count = 2
        
        if role is not None:
            conditions.append(f"role = ${param_count}")
            values.append(role)
            param_count += 1
        
        if is_active is not None:
            conditions.append(f"is_active = ${param_count}")
            values.append(is_active)
            param_count += 1
        
        values.extend([limit, offset])
        
        async with self.pool.acquire() as conn:
            return await conn.fetch(
                f"""
                SELECT * FROM users 
                WHERE {' AND '.join(conditions)}
                ORDER BY full_name ASC
                LIMIT ${param_count} OFFSET ${param_count + 1}
                """,
                *values
            )
    
    async def count_by_org(self, org_id: int) -> int:
        async with self.pool.acquire() as conn:
            return await conn.fetchval(
                "SELECT COUNT(*) FROM users WHERE org_id = $1",
                org_id
            )
    
    async def email_exists(self, email: str, exclude_user_id: Optional[int] = None) -> bool:
        async with self.pool.acquire() as conn:
            if exclude_user_id:
                return await conn.fetchval(
                    "SELECT EXISTS(SELECT 1 FROM users WHERE email = $1 AND id != $2)",
                    email, exclude_user_id
                )
            return await conn.fetchval(
                "SELECT EXISTS(SELECT 1 FROM users WHERE email = $1)",
                email
            )

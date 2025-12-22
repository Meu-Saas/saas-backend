from typing import Optional, List, Dict, Any
import asyncpg
from .base import BaseRepository


class OrganizationRepository(BaseRepository):
    @property
    def table_name(self) -> str:
        return "organizations"
    
    async def get_by_slug(self, slug: str) -> Optional[Dict[str, Any]]:
        async with self.pool.acquire() as conn:
            return await conn.fetchrow(
                "SELECT * FROM organizations WHERE slug = $1",
                slug
            )
    
    async def create(
        self,
        name: str,
        slug: str,
        logo_url: Optional[str] = None,
        settings: Optional[dict] = None
    ) -> Optional[Dict[str, Any]]:
        import json
        settings_json = json.dumps(settings) if settings else '{}'
        
        async with self.pool.acquire() as conn:
            org = await conn.fetchrow(
                """
                INSERT INTO organizations (name, slug, logo_url, settings)
                VALUES ($1, $2, $3, $4::jsonb)
                RETURNING *
                """,
                name, slug, logo_url, settings_json
            )
            
            if org:
                await conn.execute(
                    "SELECT seed_organization_defaults($1)",
                    org['id']
                )
            
            return org
    
    async def update(
        self,
        org_id: int,
        **kwargs
    ) -> Optional[Dict[str, Any]]:
        if not kwargs:
            return await self.get_by_id(org_id)
        
        allowed_fields = {"name", "logo_url", "settings", "is_active"}
        
        update_fields = []
        values = []
        param_count = 1
        
        for field, value in kwargs.items():
            if field in allowed_fields and value is not None:
                if field == "settings":
                    import json
                    update_fields.append(f"{field} = ${param_count}::jsonb")
                    values.append(json.dumps(value))
                else:
                    update_fields.append(f"{field} = ${param_count}")
                    values.append(value)
                param_count += 1
        
        if not update_fields:
            return await self.get_by_id(org_id)
        
        values.append(org_id)
        
        async with self.pool.acquire() as conn:
            return await conn.fetchrow(
                f"""
                UPDATE organizations 
                SET {', '.join(update_fields)}, updated_at = CURRENT_TIMESTAMP
                WHERE id = ${param_count}
                RETURNING *
                """,
                *values
            )
    
    async def get_with_stats(self, org_id: int) -> Optional[Dict[str, Any]]:
        async with self.pool.acquire() as conn:
            return await conn.fetchrow(
                """
                SELECT 
                    o.*,
                    (SELECT COUNT(*) FROM users WHERE org_id = o.id) as user_count,
                    (SELECT COUNT(*) FROM accounts WHERE org_id = o.id) as account_count
                FROM organizations o
                WHERE o.id = $1
                """,
                org_id
            )
    
    async def slug_exists(self, slug: str, exclude_org_id: Optional[int] = None) -> bool:
        async with self.pool.acquire() as conn:
            if exclude_org_id:
                return await conn.fetchval(
                    "SELECT EXISTS(SELECT 1 FROM organizations WHERE slug = $1 AND id != $2)",
                    slug, exclude_org_id
                )
            return await conn.fetchval(
                "SELECT EXISTS(SELECT 1 FROM organizations WHERE slug = $1)",
                slug
            )
    
    async def get_all_active(self, limit: int = 100, offset: int = 0) -> List[Dict[str, Any]]:
        async with self.pool.acquire() as conn:
            return await conn.fetch(
                """
                SELECT * FROM organizations 
                WHERE is_active = true
                ORDER BY name ASC
                LIMIT $1 OFFSET $2
                """,
                limit, offset
            )

from typing import TypeVar, Generic, Optional, List, Dict, Any, Set
from abc import ABC, abstractmethod
import asyncpg
import re

T = TypeVar('T')

SAFE_IDENTIFIER_PATTERN = re.compile(r'^[a-zA-Z_][a-zA-Z0-9_]*$')


def validate_identifier(identifier: str) -> bool:
    return bool(SAFE_IDENTIFIER_PATTERN.match(identifier))


class BaseRepository(ABC, Generic[T]):
    def __init__(self, pool: asyncpg.Pool):
        self.pool = pool
    
    @property
    @abstractmethod
    def table_name(self) -> str:
        pass
    
    @property
    def allowed_order_columns(self) -> Set[str]:
        return {"id", "created_at", "updated_at", "name"}
    
    def _validate_order_by(self, order_by: str) -> str:
        if order_by in self.allowed_order_columns and validate_identifier(order_by):
            return order_by
        return "id"
    
    async def get_by_id(self, id: int, org_id: Optional[int] = None) -> Optional[Dict[str, Any]]:
        async with self.pool.acquire() as conn:
            if org_id is not None:
                query = f"SELECT * FROM {self.table_name} WHERE id = $1 AND org_id = $2"
                return await conn.fetchrow(query, id, org_id)
            else:
                query = f"SELECT * FROM {self.table_name} WHERE id = $1"
                return await conn.fetchrow(query, id)
    
    async def get_all(
        self, 
        org_id: Optional[int] = None,
        limit: int = 100,
        offset: int = 0,
        order_by: str = "id",
        order_dir: str = "DESC"
    ) -> List[Dict[str, Any]]:
        safe_order_by = self._validate_order_by(order_by)
        order_dir = "DESC" if order_dir.upper() == "DESC" else "ASC"
        
        async with self.pool.acquire() as conn:
            if org_id is not None:
                query = f"""
                    SELECT * FROM {self.table_name} 
                    WHERE org_id = $1 
                    ORDER BY {safe_order_by} {order_dir}
                    LIMIT $2 OFFSET $3
                """
                return await conn.fetch(query, org_id, limit, offset)
            else:
                query = f"""
                    SELECT * FROM {self.table_name} 
                    ORDER BY {safe_order_by} {order_dir}
                    LIMIT $1 OFFSET $2
                """
                return await conn.fetch(query, limit, offset)
    
    async def count(self, org_id: Optional[int] = None) -> int:
        async with self.pool.acquire() as conn:
            if org_id is not None:
                query = f"SELECT COUNT(*) FROM {self.table_name} WHERE org_id = $1"
                return await conn.fetchval(query, org_id)
            else:
                query = f"SELECT COUNT(*) FROM {self.table_name}"
                return await conn.fetchval(query)
    
    async def delete(self, id: int, org_id: Optional[int] = None) -> bool:
        async with self.pool.acquire() as conn:
            if org_id is not None:
                query = f"DELETE FROM {self.table_name} WHERE id = $1 AND org_id = $2"
                result = await conn.execute(query, id, org_id)
            else:
                query = f"DELETE FROM {self.table_name} WHERE id = $1"
                result = await conn.execute(query, id)
            return result != "DELETE 0"
    
    async def exists(self, id: int, org_id: Optional[int] = None) -> bool:
        async with self.pool.acquire() as conn:
            if org_id is not None:
                query = f"SELECT EXISTS(SELECT 1 FROM {self.table_name} WHERE id = $1 AND org_id = $2)"
                return await conn.fetchval(query, id, org_id)
            else:
                query = f"SELECT EXISTS(SELECT 1 FROM {self.table_name} WHERE id = $1)"
                return await conn.fetchval(query, id)

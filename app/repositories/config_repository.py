from typing import Optional, List, Dict, Any
import asyncpg
from .base import BaseRepository


class ConfigRepository(BaseRepository):
    @property
    def table_name(self) -> str:
        return "organizations"
    
    async def get_account_categories(self, org_id: int, include_inactive: bool = False) -> List[Dict[str, Any]]:
        async with self.pool.acquire() as conn:
            if include_inactive:
                return await conn.fetch(
                    "SELECT * FROM account_categories WHERE org_id = $1 ORDER BY sort_order, name",
                    org_id
                )
            return await conn.fetch(
                "SELECT * FROM account_categories WHERE org_id = $1 AND is_active = true ORDER BY sort_order, name",
                org_id
            )
    
    async def create_account_category(
        self, org_id: int, name: str, color: str = "#6B7280", 
        description: Optional[str] = None, sort_order: int = 0
    ) -> Optional[Dict[str, Any]]:
        async with self.pool.acquire() as conn:
            return await conn.fetchrow(
                """
                INSERT INTO account_categories (org_id, name, color, description, sort_order)
                VALUES ($1, $2, $3, $4, $5)
                RETURNING *
                """,
                org_id, name, color, description, sort_order
            )
    
    async def update_account_category(
        self, category_id: int, org_id: int, **kwargs
    ) -> Optional[Dict[str, Any]]:
        allowed_fields = {"name", "color", "description", "sort_order", "is_active"}
        update_fields = []
        values = []
        param_count = 1
        
        for field, value in kwargs.items():
            if field in allowed_fields and value is not None:
                update_fields.append(f"{field} = ${param_count}")
                values.append(value)
                param_count += 1
        
        if not update_fields:
            return None
        
        values.extend([category_id, org_id])
        
        async with self.pool.acquire() as conn:
            return await conn.fetchrow(
                f"""
                UPDATE account_categories 
                SET {', '.join(update_fields)}
                WHERE id = ${param_count} AND org_id = ${param_count + 1}
                RETURNING *
                """,
                *values
            )
    
    async def get_pipeline_stages(self, org_id: int, include_inactive: bool = False) -> List[Dict[str, Any]]:
        async with self.pool.acquire() as conn:
            if include_inactive:
                return await conn.fetch(
                    "SELECT * FROM pipeline_stages WHERE org_id = $1 ORDER BY sort_order",
                    org_id
                )
            return await conn.fetch(
                "SELECT * FROM pipeline_stages WHERE org_id = $1 AND is_active = true ORDER BY sort_order",
                org_id
            )
    
    async def create_pipeline_stage(
        self, org_id: int, name: str, color: str = "#6B7280",
        probability: int = 0, sort_order: int = 0
    ) -> Optional[Dict[str, Any]]:
        async with self.pool.acquire() as conn:
            return await conn.fetchrow(
                """
                INSERT INTO pipeline_stages (org_id, name, color, probability, sort_order)
                VALUES ($1, $2, $3, $4, $5)
                RETURNING *
                """,
                org_id, name, color, probability, sort_order
            )
    
    async def update_pipeline_stage(
        self, stage_id: int, org_id: int, **kwargs
    ) -> Optional[Dict[str, Any]]:
        allowed_fields = {"name", "color", "probability", "sort_order", "is_active"}
        update_fields = []
        values = []
        param_count = 1
        
        for field, value in kwargs.items():
            if field in allowed_fields and value is not None:
                update_fields.append(f"{field} = ${param_count}")
                values.append(value)
                param_count += 1
        
        if not update_fields:
            return None
        
        values.extend([stage_id, org_id])
        
        async with self.pool.acquire() as conn:
            return await conn.fetchrow(
                f"""
                UPDATE pipeline_stages 
                SET {', '.join(update_fields)}
                WHERE id = ${param_count} AND org_id = ${param_count + 1}
                RETURNING *
                """,
                *values
            )
    
    async def get_value_zones(self, org_id: int, include_inactive: bool = False) -> List[Dict[str, Any]]:
        async with self.pool.acquire() as conn:
            if include_inactive:
                return await conn.fetch(
                    "SELECT * FROM value_zones WHERE org_id = $1 ORDER BY sort_order, name",
                    org_id
                )
            return await conn.fetch(
                "SELECT * FROM value_zones WHERE org_id = $1 AND is_active = true ORDER BY sort_order, name",
                org_id
            )
    
    async def create_value_zone(
        self, org_id: int, name: str, color: str = "#6B7280",
        min_importance: int = 1, max_importance: int = 5,
        min_performance: int = 1, max_performance: int = 5,
        description: Optional[str] = None, sort_order: int = 0
    ) -> Optional[Dict[str, Any]]:
        async with self.pool.acquire() as conn:
            return await conn.fetchrow(
                """
                INSERT INTO value_zones (org_id, name, color, min_importance, max_importance, 
                                        min_performance, max_performance, description, sort_order)
                VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9)
                RETURNING *
                """,
                org_id, name, color, min_importance, max_importance,
                min_performance, max_performance, description, sort_order
            )
    
    async def update_value_zone(
        self, zone_id: int, org_id: int, **kwargs
    ) -> Optional[Dict[str, Any]]:
        allowed_fields = {
            "name", "color", "min_importance", "max_importance",
            "min_performance", "max_performance", "description", "sort_order", "is_active"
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
            return None
        
        values.extend([zone_id, org_id])
        
        async with self.pool.acquire() as conn:
            return await conn.fetchrow(
                f"""
                UPDATE value_zones 
                SET {', '.join(update_fields)}
                WHERE id = ${param_count} AND org_id = ${param_count + 1}
                RETURNING *
                """,
                *values
            )
    
    async def get_activity_types(self, org_id: int, include_inactive: bool = False) -> List[Dict[str, Any]]:
        async with self.pool.acquire() as conn:
            if include_inactive:
                return await conn.fetch(
                    "SELECT * FROM activity_types WHERE org_id = $1 ORDER BY sort_order, name",
                    org_id
                )
            return await conn.fetch(
                "SELECT * FROM activity_types WHERE org_id = $1 AND is_active = true ORDER BY sort_order, name",
                org_id
            )
    
    async def create_activity_type(
        self, org_id: int, name: str, icon: Optional[str] = None,
        color: str = "#6B7280", sort_order: int = 0
    ) -> Optional[Dict[str, Any]]:
        async with self.pool.acquire() as conn:
            return await conn.fetchrow(
                """
                INSERT INTO activity_types (org_id, name, icon, color, sort_order)
                VALUES ($1, $2, $3, $4, $5)
                RETURNING *
                """,
                org_id, name, icon, color, sort_order
            )
    
    async def update_activity_type(
        self, type_id: int, org_id: int, **kwargs
    ) -> Optional[Dict[str, Any]]:
        allowed_fields = {"name", "icon", "color", "sort_order", "is_active"}
        update_fields = []
        values = []
        param_count = 1
        
        for field, value in kwargs.items():
            if field in allowed_fields and value is not None:
                update_fields.append(f"{field} = ${param_count}")
                values.append(value)
                param_count += 1
        
        if not update_fields:
            return None
        
        values.extend([type_id, org_id])
        
        async with self.pool.acquire() as conn:
            return await conn.fetchrow(
                f"""
                UPDATE activity_types 
                SET {', '.join(update_fields)}
                WHERE id = ${param_count} AND org_id = ${param_count + 1}
                RETURNING *
                """,
                *values
            )
    
    async def get_prioritization_criteria(self, org_id: int, include_inactive: bool = False) -> List[Dict[str, Any]]:
        async with self.pool.acquire() as conn:
            if include_inactive:
                return await conn.fetch(
                    "SELECT * FROM prioritization_criteria WHERE org_id = $1 ORDER BY sort_order, name",
                    org_id
                )
            return await conn.fetch(
                "SELECT * FROM prioritization_criteria WHERE org_id = $1 AND is_active = true ORDER BY sort_order, name",
                org_id
            )
    
    async def create_prioritization_criterion(
        self, org_id: int, name: str, weight: float = 1.0,
        description: Optional[str] = None, sort_order: int = 0
    ) -> Optional[Dict[str, Any]]:
        async with self.pool.acquire() as conn:
            return await conn.fetchrow(
                """
                INSERT INTO prioritization_criteria (org_id, name, weight, description, sort_order)
                VALUES ($1, $2, $3, $4, $5)
                RETURNING *
                """,
                org_id, name, weight, description, sort_order
            )
    
    async def update_prioritization_criterion(
        self, criterion_id: int, org_id: int, **kwargs
    ) -> Optional[Dict[str, Any]]:
        allowed_fields = {"name", "weight", "description", "sort_order", "is_active"}
        update_fields = []
        values = []
        param_count = 1
        
        for field, value in kwargs.items():
            if field in allowed_fields and value is not None:
                update_fields.append(f"{field} = ${param_count}")
                values.append(value)
                param_count += 1
        
        if not update_fields:
            return None
        
        values.extend([criterion_id, org_id])
        
        async with self.pool.acquire() as conn:
            return await conn.fetchrow(
                f"""
                UPDATE prioritization_criteria 
                SET {', '.join(update_fields)}
                WHERE id = ${param_count} AND org_id = ${param_count + 1}
                RETURNING *
                """,
                *values
            )
    
    async def get_abc_thresholds(self, org_id: int) -> Optional[Dict[str, Any]]:
        async with self.pool.acquire() as conn:
            return await conn.fetchrow(
                "SELECT * FROM abc_thresholds WHERE org_id = $1",
                org_id
            )
    
    async def update_abc_thresholds(
        self, org_id: int, a_min: float, b_min: float
    ) -> Optional[Dict[str, Any]]:
        async with self.pool.acquire() as conn:
            return await conn.fetchrow(
                """
                INSERT INTO abc_thresholds (org_id, a_min_score, b_min_score)
                VALUES ($1, $2, $3)
                ON CONFLICT (org_id) DO UPDATE 
                SET a_min_score = $2, b_min_score = $3, updated_at = CURRENT_TIMESTAMP
                RETURNING *
                """,
                org_id, a_min, b_min
            )
    
    async def get_kam_pillars(self, org_id: int, include_inactive: bool = False) -> List[Dict[str, Any]]:
        async with self.pool.acquire() as conn:
            if include_inactive:
                return await conn.fetch(
                    "SELECT * FROM kam_pillars WHERE org_id = $1 ORDER BY sort_order, name",
                    org_id
                )
            return await conn.fetch(
                "SELECT * FROM kam_pillars WHERE org_id = $1 AND is_active = true ORDER BY sort_order, name",
                org_id
            )
    
    async def get_kam_action_types(self, org_id: int, include_inactive: bool = False) -> List[Dict[str, Any]]:
        async with self.pool.acquire() as conn:
            if include_inactive:
                return await conn.fetch(
                    "SELECT * FROM kam_action_types WHERE org_id = $1 ORDER BY sort_order, name",
                    org_id
                )
            return await conn.fetch(
                "SELECT * FROM kam_action_types WHERE org_id = $1 AND is_active = true ORDER BY sort_order, name",
                org_id
            )
    
    async def delete_account_category(self, category_id: int, org_id: int) -> bool:
        async with self.pool.acquire() as conn:
            result = await conn.execute(
                "DELETE FROM account_categories WHERE id = $1 AND org_id = $2",
                category_id, org_id
            )
            return result == "DELETE 1"
    
    async def delete_pipeline_stage(self, stage_id: int, org_id: int) -> bool:
        async with self.pool.acquire() as conn:
            result = await conn.execute(
                "DELETE FROM pipeline_stages WHERE id = $1 AND org_id = $2",
                stage_id, org_id
            )
            return result == "DELETE 1"
    
    async def delete_value_zone(self, zone_id: int, org_id: int) -> bool:
        async with self.pool.acquire() as conn:
            result = await conn.execute(
                "DELETE FROM value_zones WHERE id = $1 AND org_id = $2",
                zone_id, org_id
            )
            return result == "DELETE 1"
    
    async def delete_activity_type(self, type_id: int, org_id: int) -> bool:
        async with self.pool.acquire() as conn:
            result = await conn.execute(
                "DELETE FROM activity_types WHERE id = $1 AND org_id = $2",
                type_id, org_id
            )
            return result == "DELETE 1"
    
    async def delete_prioritization_criterion(self, criterion_id: int, org_id: int) -> bool:
        async with self.pool.acquire() as conn:
            result = await conn.execute(
                "DELETE FROM prioritization_criteria WHERE id = $1 AND org_id = $2",
                criterion_id, org_id
            )
            return result == "DELETE 1"

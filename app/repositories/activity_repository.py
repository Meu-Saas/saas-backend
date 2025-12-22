from typing import Optional, List, Dict, Any
from datetime import datetime, date
import asyncpg
from .base import BaseRepository


class ActivityRepository(BaseRepository):
    @property
    def table_name(self) -> str:
        return "activities"
    
    async def create(
        self,
        org_id: int,
        user_id: int,
        title: str,
        **kwargs
    ) -> Optional[Dict[str, Any]]:
        fields = ["org_id", "user_id", "title"]
        values = [org_id, user_id, title]
        
        allowed_fields = {
            "account_id", "opportunity_id", "contact_id", "type_id",
            "description", "scheduled_at"
        }
        
        for field, value in kwargs.items():
            if field in allowed_fields and value is not None:
                fields.append(field)
                values.append(value)
        
        placeholders = [f"${i+1}" for i in range(len(values))]
        
        async with self.pool.acquire() as conn:
            return await conn.fetchrow(
                f"""
                INSERT INTO activities ({', '.join(fields)})
                VALUES ({', '.join(placeholders)})
                RETURNING *
                """,
                *values
            )
    
    async def update(
        self,
        activity_id: int,
        org_id: int,
        **kwargs
    ) -> Optional[Dict[str, Any]]:
        if not kwargs:
            return await self.get_by_id(activity_id, org_id)
        
        allowed_fields = {
            "title", "account_id", "opportunity_id", "contact_id", "type_id",
            "description", "scheduled_at", "status"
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
            return await self.get_by_id(activity_id, org_id)
        
        values.extend([activity_id, org_id])
        
        async with self.pool.acquire() as conn:
            return await conn.fetchrow(
                f"""
                UPDATE activities 
                SET {', '.join(update_fields)}, updated_at = CURRENT_TIMESTAMP
                WHERE id = ${param_count} AND org_id = ${param_count + 1}
                RETURNING *
                """,
                *values
            )
    
    async def complete(
        self,
        activity_id: int,
        org_id: int,
        notes: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        async with self.pool.acquire() as conn:
            if notes:
                return await conn.fetchrow(
                    """
                    UPDATE activities 
                    SET status = 'completed', 
                        completed_at = CURRENT_TIMESTAMP,
                        description = COALESCE(description, '') || E'\n\n' || $1,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE id = $2 AND org_id = $3
                    RETURNING *
                    """,
                    notes, activity_id, org_id
                )
            else:
                return await conn.fetchrow(
                    """
                    UPDATE activities 
                    SET status = 'completed', 
                        completed_at = CURRENT_TIMESTAMP,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE id = $1 AND org_id = $2
                    RETURNING *
                    """,
                    activity_id, org_id
                )
    
    async def reschedule(
        self,
        activity_id: int,
        org_id: int,
        scheduled_at: datetime,
        notes: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        async with self.pool.acquire() as conn:
            if notes:
                return await conn.fetchrow(
                    """
                    UPDATE activities 
                    SET status = 'rescheduled', 
                        scheduled_at = $1,
                        description = COALESCE(description, '') || E'\n\n[Reagendado] ' || $2,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE id = $3 AND org_id = $4
                    RETURNING *
                    """,
                    scheduled_at, notes, activity_id, org_id
                )
            else:
                return await conn.fetchrow(
                    """
                    UPDATE activities 
                    SET status = 'rescheduled', 
                        scheduled_at = $1,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE id = $2 AND org_id = $3
                    RETURNING *
                    """,
                    scheduled_at, activity_id, org_id
                )
    
    async def get_with_details(self, activity_id: int, org_id: int) -> Optional[Dict[str, Any]]:
        async with self.pool.acquire() as conn:
            return await conn.fetchrow(
                """
                SELECT act.*, 
                       a.name as account_name,
                       o.title as opportunity_title,
                       c.name as contact_name,
                       t.name as type_name,
                       t.icon as type_icon,
                       t.color as type_color,
                       u.full_name as user_name
                FROM activities act
                LEFT JOIN accounts a ON act.account_id = a.id
                LEFT JOIN opportunities o ON act.opportunity_id = o.id
                LEFT JOIN contacts c ON act.contact_id = c.id
                LEFT JOIN activity_types t ON act.type_id = t.id
                LEFT JOIN users u ON act.user_id = u.id
                WHERE act.id = $1 AND act.org_id = $2
                """,
                activity_id, org_id
            )
    
    async def get_all_with_details(
        self,
        org_id: int,
        user_id: Optional[int] = None,
        account_id: Optional[int] = None,
        status: Optional[str] = None,
        type_id: Optional[int] = None,
        date_from: Optional[date] = None,
        date_to: Optional[date] = None,
        limit: int = 100,
        offset: int = 0
    ) -> List[Dict[str, Any]]:
        conditions = ["act.org_id = $1"]
        values = [org_id]
        param_count = 2
        
        if user_id is not None:
            conditions.append(f"act.user_id = ${param_count}")
            values.append(user_id)
            param_count += 1
        
        if account_id is not None:
            conditions.append(f"act.account_id = ${param_count}")
            values.append(account_id)
            param_count += 1
        
        if status is not None:
            conditions.append(f"act.status = ${param_count}")
            values.append(status)
            param_count += 1
        
        if type_id is not None:
            conditions.append(f"act.type_id = ${param_count}")
            values.append(type_id)
            param_count += 1
        
        if date_from is not None:
            conditions.append(f"act.scheduled_at >= ${param_count}")
            values.append(date_from)
            param_count += 1
        
        if date_to is not None:
            conditions.append(f"act.scheduled_at <= ${param_count}")
            values.append(date_to)
            param_count += 1
        
        values.extend([limit, offset])
        
        async with self.pool.acquire() as conn:
            return await conn.fetch(
                f"""
                SELECT act.*, 
                       a.name as account_name,
                       o.title as opportunity_title,
                       c.name as contact_name,
                       t.name as type_name,
                       t.icon as type_icon,
                       t.color as type_color,
                       u.full_name as user_name
                FROM activities act
                LEFT JOIN accounts a ON act.account_id = a.id
                LEFT JOIN opportunities o ON act.opportunity_id = o.id
                LEFT JOIN contacts c ON act.contact_id = c.id
                LEFT JOIN activity_types t ON act.type_id = t.id
                LEFT JOIN users u ON act.user_id = u.id
                WHERE {' AND '.join(conditions)}
                ORDER BY act.scheduled_at ASC NULLS LAST
                LIMIT ${param_count} OFFSET ${param_count + 1}
                """,
                *values
            )
    
    async def get_today_and_overdue(self, org_id: int, user_id: int) -> List[Dict[str, Any]]:
        async with self.pool.acquire() as conn:
            return await conn.fetch(
                """
                SELECT act.*, 
                       a.name as account_name,
                       o.title as opportunity_title,
                       c.name as contact_name,
                       t.name as type_name,
                       t.icon as type_icon,
                       t.color as type_color
                FROM activities act
                LEFT JOIN accounts a ON act.account_id = a.id
                LEFT JOIN opportunities o ON act.opportunity_id = o.id
                LEFT JOIN contacts c ON act.contact_id = c.id
                LEFT JOIN activity_types t ON act.type_id = t.id
                WHERE act.org_id = $1 
                  AND act.user_id = $2 
                  AND act.status = 'pending'
                  AND (
                      DATE(act.scheduled_at) = CURRENT_DATE 
                      OR act.scheduled_at < CURRENT_TIMESTAMP
                  )
                ORDER BY act.scheduled_at ASC
                """,
                org_id, user_id
            )
    
    async def get_summary(self, org_id: int, user_id: Optional[int] = None) -> Dict[str, int]:
        async with self.pool.acquire() as conn:
            if user_id:
                row = await conn.fetchrow(
                    """
                    SELECT 
                        COUNT(*) as total,
                        COUNT(*) FILTER (WHERE status = 'pending') as pending,
                        COUNT(*) FILTER (WHERE status = 'completed') as completed,
                        COUNT(*) FILTER (WHERE status = 'pending' AND scheduled_at < CURRENT_TIMESTAMP) as overdue,
                        COUNT(*) FILTER (WHERE status = 'pending' AND DATE(scheduled_at) = CURRENT_DATE) as today
                    FROM activities
                    WHERE org_id = $1 AND user_id = $2
                    """,
                    org_id, user_id
                )
            else:
                row = await conn.fetchrow(
                    """
                    SELECT 
                        COUNT(*) as total,
                        COUNT(*) FILTER (WHERE status = 'pending') as pending,
                        COUNT(*) FILTER (WHERE status = 'completed') as completed,
                        COUNT(*) FILTER (WHERE status = 'pending' AND scheduled_at < CURRENT_TIMESTAMP) as overdue,
                        COUNT(*) FILTER (WHERE status = 'pending' AND DATE(scheduled_at) = CURRENT_DATE) as today
                    FROM activities
                    WHERE org_id = $1
                    """,
                    org_id
                )
            
            return dict(row) if row else {
                "total": 0, "pending": 0, "completed": 0, "overdue": 0, "today": 0
            }
    
    async def count_filtered(
        self,
        org_id: int,
        user_id: Optional[int] = None,
        account_id: Optional[int] = None,
        status: Optional[str] = None,
        type_id: Optional[int] = None
    ) -> int:
        conditions = ["org_id = $1"]
        values = [org_id]
        param_count = 2
        
        if user_id is not None:
            conditions.append(f"user_id = ${param_count}")
            values.append(user_id)
            param_count += 1
        
        if account_id is not None:
            conditions.append(f"account_id = ${param_count}")
            values.append(account_id)
            param_count += 1
        
        if status is not None:
            conditions.append(f"status = ${param_count}")
            values.append(status)
            param_count += 1
        
        if type_id is not None:
            conditions.append(f"type_id = ${param_count}")
            values.append(type_id)
            param_count += 1
        
        async with self.pool.acquire() as conn:
            return await conn.fetchval(
                f"SELECT COUNT(*) FROM activities WHERE {' AND '.join(conditions)}",
                *values
            )

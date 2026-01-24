from typing import Optional, List, Dict, Any
import asyncpg
from .base import BaseRepository


class KAMPlanRepository(BaseRepository):
    @property
    def table_name(self) -> str:
        return "kam_pillars"
    
    async def get_pillars_by_account(
        self, account_id: int, org_id: int
    ) -> List[Dict[str, Any]]:
        async with self.pool.acquire() as conn:
            query = """
                SELECT * FROM kam_pillars 
                WHERE account_id = $1 AND org_id = $2
                ORDER BY id
            """
            return await conn.fetch(query, account_id, org_id)
    
    async def get_pillar_with_items(
        self, pillar_id: int, org_id: int
    ) -> Optional[Dict[str, Any]]:
        async with self.pool.acquire() as conn:
            pillar = await conn.fetchrow(
                "SELECT * FROM kam_pillars WHERE id = $1 AND org_id = $2",
                pillar_id, org_id
            )
            if not pillar:
                return None
            
            items = await conn.fetch(
                "SELECT * FROM kam_maturity_items WHERE pillar_id = $1 ORDER BY id",
                pillar_id
            )
            
            result = dict(pillar)
            result['maturity_items'] = [dict(i) for i in items]
            return result
    
    async def create_pillar(
        self, account_id: int, org_id: int, **kwargs
    ) -> Dict[str, Any]:
        async with self.pool.acquire() as conn:
            maturity_items = kwargs.pop('maturity_items', [])
            
            query = """
                INSERT INTO kam_pillars (
                    account_id, org_id, name, description, 
                    tactical_description, strategic_description,
                    current_level, kam_analysis
                ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8)
                RETURNING *
            """
            pillar = await conn.fetchrow(
                query,
                account_id, org_id,
                kwargs.get('name'),
                kwargs.get('description'),
                kwargs.get('tactical_description'),
                kwargs.get('strategic_description'),
                kwargs.get('current_level', 'tactical'),
                kwargs.get('kam_analysis')
            )
            
            for item in maturity_items:
                await conn.execute(
                    """
                    INSERT INTO kam_maturity_items (pillar_id, description, is_checked, score)
                    VALUES ($1, $2, $3, $4)
                    """,
                    pillar['id'], item.get('description'), 
                    item.get('is_checked', False), item.get('score', 0)
                )
            
            return await self.get_pillar_with_items(pillar['id'], org_id)
    
    async def update_pillar(
        self, pillar_id: int, org_id: int, **kwargs
    ) -> Optional[Dict[str, Any]]:
        async with self.pool.acquire() as conn:
            maturity_items = kwargs.pop('maturity_items', None)
            
            if kwargs:
                set_clauses = []
                values = []
                idx = 1
                
                for key, value in kwargs.items():
                    if value is not None:
                        set_clauses.append(f"{key} = ${idx}")
                        values.append(value.value if hasattr(value, 'value') else value)
                        idx += 1
                
                if set_clauses:
                    set_clauses.append(f"updated_at = NOW()")
                    values.extend([pillar_id, org_id])
                    
                    query = f"""
                        UPDATE kam_pillars 
                        SET {', '.join(set_clauses)}
                        WHERE id = ${idx} AND org_id = ${idx + 1}
                        RETURNING *
                    """
                    await conn.fetchrow(query, *values)
            
            if maturity_items is not None:
                await conn.execute(
                    "DELETE FROM kam_maturity_items WHERE pillar_id = $1",
                    pillar_id
                )
                for item in maturity_items:
                    await conn.execute(
                        """
                        INSERT INTO kam_maturity_items (pillar_id, description, is_checked, score)
                        VALUES ($1, $2, $3, $4)
                        """,
                        pillar_id, item.get('description'),
                        item.get('is_checked', False), item.get('score', 0)
                    )
            
            return await self.get_pillar_with_items(pillar_id, org_id)


class DiagnosticRepository(BaseRepository):
    @property
    def table_name(self) -> str:
        return "kam_diagnostics"
    
    async def get_by_account(
        self, account_id: int, org_id: int
    ) -> Optional[Dict[str, Any]]:
        async with self.pool.acquire() as conn:
            return await conn.fetchrow(
                "SELECT * FROM kam_diagnostics WHERE account_id = $1 AND org_id = $2",
                account_id, org_id
            )
    
    async def get_with_pains(
        self, account_id: int, org_id: int
    ) -> Optional[Dict[str, Any]]:
        async with self.pool.acquire() as conn:
            diagnostic = await conn.fetchrow(
                "SELECT * FROM kam_diagnostics WHERE account_id = $1 AND org_id = $2",
                account_id, org_id
            )
            if not diagnostic:
                return None
            
            pains = await conn.fetch(
                "SELECT * FROM kam_pains WHERE diagnostic_id = $1 ORDER BY id",
                diagnostic['id']
            )
            
            result = dict(diagnostic)
            result['pains'] = [dict(p) for p in pains]
            return result
    
    async def create_or_update(
        self, account_id: int, org_id: int, **kwargs
    ) -> Dict[str, Any]:
        async with self.pool.acquire() as conn:
            existing = await self.get_by_account(account_id, org_id)
            
            if existing:
                set_clauses = []
                values = []
                idx = 1
                
                for key, value in kwargs.items():
                    set_clauses.append(f"{key} = ${idx}")
                    values.append(value)
                    idx += 1
                
                set_clauses.append("updated_at = NOW()")
                values.extend([account_id, org_id])
                
                query = f"""
                    UPDATE kam_diagnostics 
                    SET {', '.join(set_clauses)}
                    WHERE account_id = ${idx} AND org_id = ${idx + 1}
                    RETURNING *
                """
                return dict(await conn.fetchrow(query, *values))
            else:
                query = """
                    INSERT INTO kam_diagnostics (
                        account_id, org_id, current_situation, strategic_objectives,
                        main_initiatives, swot_strengths, swot_weaknesses,
                        swot_opportunities, swot_threats
                    ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9)
                    RETURNING *
                """
                return dict(await conn.fetchrow(
                    query, account_id, org_id,
                    kwargs.get('current_situation'),
                    kwargs.get('strategic_objectives'),
                    kwargs.get('main_initiatives'),
                    kwargs.get('swot_strengths'),
                    kwargs.get('swot_weaknesses'),
                    kwargs.get('swot_opportunities'),
                    kwargs.get('swot_threats')
                ))


class PainRepository(BaseRepository):
    @property
    def table_name(self) -> str:
        return "kam_pains"
    
    async def get_by_diagnostic(
        self, diagnostic_id: int, org_id: int
    ) -> List[Dict[str, Any]]:
        async with self.pool.acquire() as conn:
            return await conn.fetch(
                "SELECT * FROM kam_pains WHERE diagnostic_id = $1 AND org_id = $2 ORDER BY id",
                diagnostic_id, org_id
            )
    
    async def create(
        self, diagnostic_id: int, org_id: int, **kwargs
    ) -> Dict[str, Any]:
        async with self.pool.acquire() as conn:
            query = """
                INSERT INTO kam_pains (
                    diagnostic_id, org_id, description, impact, priority, affected_area
                ) VALUES ($1, $2, $3, $4, $5, $6)
                RETURNING *
            """
            return dict(await conn.fetchrow(
                query, diagnostic_id, org_id,
                kwargs.get('description'),
                kwargs.get('impact', 'medium'),
                kwargs.get('priority', 'medium'),
                kwargs.get('affected_area')
            ))
    
    async def update(
        self, pain_id: int, org_id: int, **kwargs
    ) -> Optional[Dict[str, Any]]:
        async with self.pool.acquire() as conn:
            set_clauses = []
            values = []
            idx = 1
            
            for key, value in kwargs.items():
                if value is not None:
                    set_clauses.append(f"{key} = ${idx}")
                    values.append(value.value if hasattr(value, 'value') else value)
                    idx += 1
            
            if not set_clauses:
                return await self.get_by_id(pain_id, org_id)
            
            set_clauses.append("updated_at = NOW()")
            values.extend([pain_id, org_id])
            
            query = f"""
                UPDATE kam_pains 
                SET {', '.join(set_clauses)}
                WHERE id = ${idx} AND org_id = ${idx + 1}
                RETURNING *
            """
            return dict(await conn.fetchrow(query, *values))


class StakeholderRepository(BaseRepository):
    @property
    def table_name(self) -> str:
        return "kam_stakeholders"
    
    async def get_by_account(
        self, account_id: int, org_id: int
    ) -> List[Dict[str, Any]]:
        async with self.pool.acquire() as conn:
            # Only select columns that match the Stakeholder schema
            # Don't include contact_full_name as it's not in the schema
            rows = await conn.fetch(
                """
                SELECT s.id, s.org_id, s.account_id, s.contact_id, s.contact_name,
                       s.role, s.area, s.power_level, s.support_level, s.relationship_level,
                       s.objective, s.engagement_strategy, s.show_in_orgchart, s.superior_id,
                       s.created_at, s.updated_at
                FROM kam_stakeholders s
                WHERE s.account_id = $1 AND s.org_id = $2
                ORDER BY s.power_level DESC, s.id
                """,
                account_id, org_id
            )
            # Convert asyncpg.Record to dict for proper serialization
            return [dict(row) for row in rows]
    
    async def create(
        self, account_id: int, org_id: int, **kwargs
    ) -> Dict[str, Any]:
        async with self.pool.acquire() as conn:
            query = """
                INSERT INTO kam_stakeholders (
                    account_id, org_id, contact_id, contact_name, role, area,
                    power_level, support_level, relationship_level,
                    objective, engagement_strategy, show_in_orgchart, superior_id
                ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13)
                RETURNING *
            """
            return dict(await conn.fetchrow(
                query, account_id, org_id,
                kwargs.get('contact_id'),
                kwargs.get('contact_name'),
                kwargs.get('role'),
                kwargs.get('area'),
                kwargs.get('power_level', 1),
                kwargs.get('support_level', 'neutral'),
                kwargs.get('relationship_level', 'neutral'),
                kwargs.get('objective'),
                kwargs.get('engagement_strategy'),
                kwargs.get('show_in_orgchart', True),
                kwargs.get('superior_id')
            ))
    
    async def update(
        self, stakeholder_id: int, org_id: int, **kwargs
    ) -> Optional[Dict[str, Any]]:
        async with self.pool.acquire() as conn:
            set_clauses = []
            values = []
            idx = 1
            
            for key, value in kwargs.items():
                if value is not None:
                    set_clauses.append(f"{key} = ${idx}")
                    values.append(value.value if hasattr(value, 'value') else value)
                    idx += 1
            
            if not set_clauses:
                return await self.get_by_id(stakeholder_id, org_id)
            
            set_clauses.append("updated_at = NOW()")
            values.extend([stakeholder_id, org_id])
            
            query = f"""
                UPDATE kam_stakeholders 
                SET {', '.join(set_clauses)}
                WHERE id = ${idx} AND org_id = ${idx + 1}
                RETURNING *
            """
            return dict(await conn.fetchrow(query, *values))


class WalletShareRepository(BaseRepository):
    @property
    def table_name(self) -> str:
        return "kam_wallet_share"
    
    async def get_by_account(
        self, account_id: int, org_id: int
    ) -> List[Dict[str, Any]]:
        async with self.pool.acquire() as conn:
            return await conn.fetch(
                """
                SELECT *, 
                    CASE WHEN annual_potential > 0 
                        THEN ROUND((current_revenue / annual_potential * 100)::numeric, 2)
                        ELSE 0 
                    END as participation_percentage,
                    (annual_potential - current_revenue) as gap
                FROM kam_wallet_share 
                WHERE account_id = $1 AND org_id = $2
                ORDER BY annual_potential DESC
                """,
                account_id, org_id
            )
    
    async def create(
        self, account_id: int, org_id: int, **kwargs
    ) -> Dict[str, Any]:
        async with self.pool.acquire() as conn:
            query = """
                INSERT INTO kam_wallet_share (
                    account_id, org_id, business_line, annual_potential,
                    current_revenue, priority
                ) VALUES ($1, $2, $3, $4, $5, $6)
                RETURNING *, 
                    CASE WHEN annual_potential > 0 
                        THEN ROUND((current_revenue / annual_potential * 100)::numeric, 2)
                        ELSE 0 
                    END as participation_percentage,
                    (annual_potential - current_revenue) as gap
            """
            return dict(await conn.fetchrow(
                query, account_id, org_id,
                kwargs.get('business_line'),
                kwargs.get('annual_potential', 0),
                kwargs.get('current_revenue', 0),
                kwargs.get('priority', 'medium')
            ))
    
    async def update(
        self, line_id: int, org_id: int, **kwargs
    ) -> Optional[Dict[str, Any]]:
        async with self.pool.acquire() as conn:
            set_clauses = []
            values = []
            idx = 1
            
            for key, value in kwargs.items():
                if value is not None:
                    set_clauses.append(f"{key} = ${idx}")
                    values.append(value.value if hasattr(value, 'value') else value)
                    idx += 1
            
            if not set_clauses:
                return await self.get_by_id(line_id, org_id)
            
            set_clauses.append("updated_at = NOW()")
            values.extend([line_id, org_id])
            
            query = f"""
                UPDATE kam_wallet_share 
                SET {', '.join(set_clauses)}
                WHERE id = ${idx} AND org_id = ${idx + 1}
                RETURNING *, 
                    CASE WHEN annual_potential > 0 
                        THEN ROUND((current_revenue / annual_potential * 100)::numeric, 2)
                        ELSE 0 
                    END as participation_percentage,
                    (annual_potential - current_revenue) as gap
            """
            return dict(await conn.fetchrow(query, *values))


class KAMActionRepository(BaseRepository):
    @property
    def table_name(self) -> str:
        return "kam_actions"
    
    async def get_by_account(
        self, account_id: int, org_id: int
    ) -> List[Dict[str, Any]]:
        async with self.pool.acquire() as conn:
            return await conn.fetch(
                """
                SELECT a.*, s.contact_name as main_stakeholder_name
                FROM kam_actions a
                LEFT JOIN kam_stakeholders s ON a.main_stakeholder_id = s.id
                WHERE a.account_id = $1 AND a.org_id = $2
                ORDER BY a.planned_start_date, a.id
                """,
                account_id, org_id
            )
    
    async def create(
        self, account_id: int, org_id: int, **kwargs
    ) -> Dict[str, Any]:
        async with self.pool.acquire() as conn:
            query = """
                INSERT INTO kam_actions (
                    account_id, org_id, strategic_objective, action, action_type,
                    main_stakeholder_id, responsible, planned_start_date,
                    planned_end_date, status, result
                ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11)
                RETURNING *
            """
            action = await conn.fetchrow(
                query, account_id, org_id,
                kwargs.get('strategic_objective'),
                kwargs.get('action'),
                kwargs.get('action_type'),
                kwargs.get('main_stakeholder_id'),
                kwargs.get('responsible'),
                kwargs.get('planned_start_date'),
                kwargs.get('planned_end_date'),
                kwargs.get('status', 'planned'),
                kwargs.get('result')
            )
            
            result = dict(action)
            if action['main_stakeholder_id']:
                stakeholder = await conn.fetchrow(
                    "SELECT contact_name FROM kam_stakeholders WHERE id = $1",
                    action['main_stakeholder_id']
                )
                result['main_stakeholder_name'] = stakeholder['contact_name'] if stakeholder else None
            else:
                result['main_stakeholder_name'] = None
            
            return result
    
    async def update(
        self, action_id: int, org_id: int, **kwargs
    ) -> Optional[Dict[str, Any]]:
        async with self.pool.acquire() as conn:
            set_clauses = []
            values = []
            idx = 1
            
            for key, value in kwargs.items():
                if value is not None:
                    set_clauses.append(f"{key} = ${idx}")
                    values.append(value.value if hasattr(value, 'value') else value)
                    idx += 1
            
            if not set_clauses:
                return await self.get_by_id(action_id, org_id)
            
            set_clauses.append("updated_at = NOW()")
            values.extend([action_id, org_id])
            
            query = f"""
                UPDATE kam_actions 
                SET {', '.join(set_clauses)}
                WHERE id = ${idx} AND org_id = ${idx + 1}
                RETURNING *
            """
            action = await conn.fetchrow(query, *values)
            
            if action:
                result = dict(action)
                if action['main_stakeholder_id']:
                    stakeholder = await conn.fetchrow(
                        "SELECT contact_name FROM kam_stakeholders WHERE id = $1",
                        action['main_stakeholder_id']
                    )
                    result['main_stakeholder_name'] = stakeholder['contact_name'] if stakeholder else None
                else:
                    result['main_stakeholder_name'] = None
                return result
            return None


class RiskRepository(BaseRepository):
    @property
    def table_name(self) -> str:
        return "kam_risks"
    
    async def get_by_account(
        self, account_id: int, org_id: int
    ) -> List[Dict[str, Any]]:
        async with self.pool.acquire() as conn:
            return await conn.fetch(
                """
                SELECT *, (probability * impact) as exposure
                FROM kam_risks 
                WHERE account_id = $1 AND org_id = $2
                ORDER BY (probability * impact) DESC, id
                """,
                account_id, org_id
            )
    
    async def create(
        self, account_id: int, org_id: int, **kwargs
    ) -> Dict[str, Any]:
        async with self.pool.acquire() as conn:
            query = """
                INSERT INTO kam_risks (
                    account_id, org_id, description, type, probability,
                    impact, mitigation_plan
                ) VALUES ($1, $2, $3, $4, $5, $6, $7)
                RETURNING *, (probability * impact) as exposure
            """
            return dict(await conn.fetchrow(
                query, account_id, org_id,
                kwargs.get('description'),
                kwargs.get('type', 'operational'),
                kwargs.get('probability', 1),
                kwargs.get('impact', 1),
                kwargs.get('mitigation_plan')
            ))
    
    async def update(
        self, risk_id: int, org_id: int, **kwargs
    ) -> Optional[Dict[str, Any]]:
        async with self.pool.acquire() as conn:
            set_clauses = []
            values = []
            idx = 1
            
            for key, value in kwargs.items():
                if value is not None:
                    set_clauses.append(f"{key} = ${idx}")
                    values.append(value.value if hasattr(value, 'value') else value)
                    idx += 1
            
            if not set_clauses:
                return await self.get_by_id(risk_id, org_id)
            
            set_clauses.append("updated_at = NOW()")
            values.extend([risk_id, org_id])
            
            query = f"""
                UPDATE kam_risks 
                SET {', '.join(set_clauses)}
                WHERE id = ${idx} AND org_id = ${idx + 1}
                RETURNING *, (probability * impact) as exposure
            """
            return dict(await conn.fetchrow(query, *values))


class CompetitorRepository(BaseRepository):
    @property
    def table_name(self) -> str:
        return "kam_competitors"
    
    async def get_by_account(
        self, account_id: int, org_id: int
    ) -> List[Dict[str, Any]]:
        async with self.pool.acquire() as conn:
            return await conn.fetch(
                """
                SELECT * FROM kam_competitors 
                WHERE account_id = $1 AND org_id = $2
                ORDER BY perceived_strength DESC, id
                """,
                account_id, org_id
            )
    
    async def create(
        self, account_id: int, org_id: int, **kwargs
    ) -> Dict[str, Any]:
        async with self.pool.acquire() as conn:
            query = """
                INSERT INTO kam_competitors (
                    account_id, org_id, name, area, perceived_strength,
                    strong_points, weak_points
                ) VALUES ($1, $2, $3, $4, $5, $6, $7)
                RETURNING *
            """
            return dict(await conn.fetchrow(
                query, account_id, org_id,
                kwargs.get('name'),
                kwargs.get('area'),
                kwargs.get('perceived_strength', 1),
                kwargs.get('strong_points'),
                kwargs.get('weak_points')
            ))
    
    async def update(
        self, competitor_id: int, org_id: int, **kwargs
    ) -> Optional[Dict[str, Any]]:
        async with self.pool.acquire() as conn:
            set_clauses = []
            values = []
            idx = 1
            
            for key, value in kwargs.items():
                if value is not None:
                    set_clauses.append(f"{key} = ${idx}")
                    values.append(value)
                    idx += 1
            
            if not set_clauses:
                return await self.get_by_id(competitor_id, org_id)
            
            set_clauses.append("updated_at = NOW()")
            values.extend([competitor_id, org_id])
            
            query = f"""
                UPDATE kam_competitors 
                SET {', '.join(set_clauses)}
                WHERE id = ${idx} AND org_id = ${idx + 1}
                RETURNING *
            """
            return dict(await conn.fetchrow(query, *values))

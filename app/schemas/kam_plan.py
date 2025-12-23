from typing import Optional, List
from pydantic import BaseModel
from datetime import datetime
from enum import Enum
from .base import BaseSchema, TimestampMixin


class PillarLevel(str, Enum):
    tactical = "tactical"
    transition = "transition"
    strategic = "strategic"


class ImpactLevel(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"


class SupportLevel(str, Enum):
    supporter = "supporter"
    neutral = "neutral"
    opponent = "opponent"


class RelationshipLevel(str, Enum):
    cold = "cold"
    neutral = "neutral"
    good = "good"
    sponsor = "sponsor"


class ActionStatus(str, Enum):
    planned = "planned"
    in_progress = "in_progress"
    completed = "completed"
    cancelled = "cancelled"


class RiskType(str, Enum):
    financial = "financial"
    political = "political"
    technical = "technical"
    operational = "operational"


class MaturityItemBase(BaseModel):
    description: str
    is_checked: bool = False
    score: int = 0


class MaturityItem(MaturityItemBase):
    id: int


class MaturityItemCreate(MaturityItemBase):
    pass


class PillarBase(BaseModel):
    name: str
    description: Optional[str] = None
    tactical_description: Optional[str] = None
    strategic_description: Optional[str] = None
    current_level: PillarLevel = PillarLevel.tactical
    kam_analysis: Optional[str] = None


class Pillar(PillarBase, TimestampMixin):
    id: int
    account_id: int
    org_id: int
    maturity_items: List[MaturityItem] = []


class PillarCreate(PillarBase):
    maturity_items: List[MaturityItemCreate] = []


class PillarUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    tactical_description: Optional[str] = None
    strategic_description: Optional[str] = None
    current_level: Optional[PillarLevel] = None
    kam_analysis: Optional[str] = None
    maturity_items: Optional[List[MaturityItemCreate]] = None


class DiagnosticBase(BaseModel):
    current_situation: Optional[str] = None
    strategic_objectives: Optional[str] = None
    main_initiatives: Optional[str] = None
    swot_strengths: Optional[str] = None
    swot_weaknesses: Optional[str] = None
    swot_opportunities: Optional[str] = None
    swot_threats: Optional[str] = None


class Diagnostic(DiagnosticBase, TimestampMixin):
    id: int
    account_id: int
    org_id: int


class DiagnosticCreate(DiagnosticBase):
    pass


class DiagnosticUpdate(DiagnosticBase):
    pass


class PainBase(BaseModel):
    description: str
    impact: ImpactLevel = ImpactLevel.medium
    priority: ImpactLevel = ImpactLevel.medium
    affected_area: Optional[str] = None


class Pain(PainBase, TimestampMixin):
    id: int
    diagnostic_id: int
    org_id: int


class PainCreate(PainBase):
    pass


class PainUpdate(BaseModel):
    description: Optional[str] = None
    impact: Optional[ImpactLevel] = None
    priority: Optional[ImpactLevel] = None
    affected_area: Optional[str] = None


class StakeholderBase(BaseModel):
    contact_id: Optional[int] = None
    contact_name: str
    role: Optional[str] = None
    area: Optional[str] = None
    power_level: int = 1
    support_level: SupportLevel = SupportLevel.neutral
    relationship_level: RelationshipLevel = RelationshipLevel.neutral
    objective: Optional[str] = None
    engagement_strategy: Optional[str] = None
    show_in_orgchart: bool = True
    superior_id: Optional[int] = None


class Stakeholder(StakeholderBase, TimestampMixin):
    id: int
    account_id: int
    org_id: int


class StakeholderCreate(StakeholderBase):
    pass


class StakeholderUpdate(BaseModel):
    contact_id: Optional[int] = None
    contact_name: Optional[str] = None
    role: Optional[str] = None
    area: Optional[str] = None
    power_level: Optional[int] = None
    support_level: Optional[SupportLevel] = None
    relationship_level: Optional[RelationshipLevel] = None
    objective: Optional[str] = None
    engagement_strategy: Optional[str] = None
    show_in_orgchart: Optional[bool] = None
    superior_id: Optional[int] = None


class WalletShareLineBase(BaseModel):
    business_line: str
    annual_potential: float = 0
    current_revenue: float = 0
    priority: ImpactLevel = ImpactLevel.medium


class WalletShareLine(WalletShareLineBase, TimestampMixin):
    id: int
    account_id: int
    org_id: int
    participation_percentage: float = 0
    gap: float = 0


class WalletShareLineCreate(WalletShareLineBase):
    pass


class WalletShareLineUpdate(BaseModel):
    business_line: Optional[str] = None
    annual_potential: Optional[float] = None
    current_revenue: Optional[float] = None
    priority: Optional[ImpactLevel] = None


class KAMActionBase(BaseModel):
    strategic_objective: str
    action: str
    action_type: Optional[str] = None
    main_stakeholder_id: Optional[int] = None
    responsible: Optional[str] = None
    planned_start_date: Optional[datetime] = None
    planned_end_date: Optional[datetime] = None
    status: ActionStatus = ActionStatus.planned
    result: Optional[str] = None


class KAMAction(KAMActionBase, TimestampMixin):
    id: int
    account_id: int
    org_id: int
    main_stakeholder_name: Optional[str] = None


class KAMActionCreate(KAMActionBase):
    pass


class KAMActionUpdate(BaseModel):
    strategic_objective: Optional[str] = None
    action: Optional[str] = None
    action_type: Optional[str] = None
    main_stakeholder_id: Optional[int] = None
    responsible: Optional[str] = None
    planned_start_date: Optional[datetime] = None
    planned_end_date: Optional[datetime] = None
    status: Optional[ActionStatus] = None
    result: Optional[str] = None


class RiskBase(BaseModel):
    description: str
    type: RiskType = RiskType.operational
    probability: int = 1
    impact: int = 1
    mitigation_plan: Optional[str] = None


class Risk(RiskBase, TimestampMixin):
    id: int
    account_id: int
    org_id: int
    exposure: int = 1


class RiskCreate(RiskBase):
    pass


class RiskUpdate(BaseModel):
    description: Optional[str] = None
    type: Optional[RiskType] = None
    probability: Optional[int] = None
    impact: Optional[int] = None
    mitigation_plan: Optional[str] = None


class CompetitorBase(BaseModel):
    name: str
    area: Optional[str] = None
    perceived_strength: int = 1
    strong_points: Optional[str] = None
    weak_points: Optional[str] = None


class Competitor(CompetitorBase, TimestampMixin):
    id: int
    account_id: int
    org_id: int


class CompetitorCreate(CompetitorBase):
    pass


class CompetitorUpdate(BaseModel):
    name: Optional[str] = None
    area: Optional[str] = None
    perceived_strength: Optional[int] = None
    strong_points: Optional[str] = None
    weak_points: Optional[str] = None

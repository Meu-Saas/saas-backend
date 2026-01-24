from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List
from enum import Enum


class RiskCategory(str, Enum):
    COMPETITIVE = "competitive"
    RELATIONSHIP = "relationship"
    FINANCIAL = "financial"
    OPERATIONAL = "operational"
    STRATEGIC = "strategic"
    TECHNICAL = "technical"
    ORGANIZATIONAL = "organizational"


class RiskSeverity(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class RiskStatus(str, Enum):
    IDENTIFIED = "identified"
    MONITORING = "monitoring"
    MITIGATING = "mitigating"
    RESOLVED = "resolved"
    ACCEPTED = "accepted"


@dataclass
class RiskFactor:
    id: Optional[int] = None
    relationship_risk_id: Optional[int] = None
    account_id: int = 0
    org_id: int = 0
    
    title: str = ""
    description: str = ""
    
    category: RiskCategory = RiskCategory.RELATIONSHIP
    severity: RiskSeverity = RiskSeverity.MEDIUM
    status: RiskStatus = RiskStatus.IDENTIFIED
    
    probability: int = 5
    impact: int = 5
    
    triggers: List[str] = field(default_factory=list)
    indicators: List[str] = field(default_factory=list)
    
    mitigation_plan: str = ""
    mitigation_actions: List[str] = field(default_factory=list)
    contingency_plan: str = ""
    
    owner_id: Optional[int] = None
    owner_name: str = ""
    
    identified_date: Optional[datetime] = None
    review_date: Optional[datetime] = None
    resolved_date: Optional[datetime] = None
    
    notes: str = ""
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    def calculate_risk_score(self) -> int:
        return self.probability * self.impact
    
    def get_risk_level(self) -> str:
        score = self.calculate_risk_score()
        if score >= 70:
            return "critical"
        elif score >= 50:
            return "high"
        elif score >= 25:
            return "medium"
        else:
            return "low"
    
    def needs_review(self) -> bool:
        if not self.review_date:
            return True
        return datetime.utcnow() >= self.review_date
    
    def is_active(self) -> bool:
        return self.status not in [RiskStatus.RESOLVED, RiskStatus.ACCEPTED]
    
    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "relationship_risk_id": self.relationship_risk_id,
            "account_id": self.account_id,
            "org_id": self.org_id,
            "title": self.title,
            "description": self.description,
            "category": self.category.value,
            "severity": self.severity.value,
            "status": self.status.value,
            "probability": self.probability,
            "impact": self.impact,
            "risk_score": self.calculate_risk_score(),
            "risk_level": self.get_risk_level(),
            "triggers": self.triggers,
            "indicators": self.indicators,
            "mitigation_plan": self.mitigation_plan,
            "mitigation_actions": self.mitigation_actions,
            "contingency_plan": self.contingency_plan,
            "owner_id": self.owner_id,
            "owner_name": self.owner_name,
            "identified_date": self.identified_date.isoformat() if self.identified_date else None,
            "review_date": self.review_date.isoformat() if self.review_date else None,
            "resolved_date": self.resolved_date.isoformat() if self.resolved_date else None,
            "needs_review": self.needs_review(),
            "is_active": self.is_active(),
            "notes": self.notes,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


@dataclass
class RelationshipRisk:
    id: Optional[int] = None
    account_id: int = 0
    org_id: int = 0
    
    risk_factors: List[RiskFactor] = field(default_factory=list)
    
    overall_risk_score: int = 0
    
    competitive_threats: List[str] = field(default_factory=list)
    competitor_names: List[str] = field(default_factory=list)
    
    churn_probability: float = 0.0
    churn_indicators: List[str] = field(default_factory=list)
    
    last_assessment_date: Optional[datetime] = None
    next_assessment_date: Optional[datetime] = None
    
    notes: str = ""
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    def calculate_overall_risk_score(self) -> int:
        if not self.risk_factors:
            return 0
        
        active_risks = [r for r in self.risk_factors if r.is_active()]
        if not active_risks:
            return 0
        
        severity_weights = {
            RiskSeverity.CRITICAL: 2.0,
            RiskSeverity.HIGH: 1.5,
            RiskSeverity.MEDIUM: 1.0,
            RiskSeverity.LOW: 0.5,
        }
        
        weighted_scores = []
        for risk in active_risks:
            weight = severity_weights.get(risk.severity, 1.0)
            weighted_scores.append(risk.calculate_risk_score() * weight)
        
        avg_weighted = sum(weighted_scores) / len(weighted_scores)
        return min(int(avg_weighted), 100)
    
    def get_risk_level(self) -> str:
        score = self.calculate_overall_risk_score()
        if score >= 70:
            return "critical"
        elif score >= 50:
            return "high"
        elif score >= 25:
            return "medium"
        else:
            return "low"
    
    def get_critical_risks(self) -> List[RiskFactor]:
        return [r for r in self.risk_factors if r.severity == RiskSeverity.CRITICAL and r.is_active()]
    
    def get_risks_needing_review(self) -> List[RiskFactor]:
        return [r for r in self.risk_factors if r.needs_review() and r.is_active()]
    
    def get_risks_by_category(self, category: RiskCategory) -> List[RiskFactor]:
        return [r for r in self.risk_factors if r.category == category and r.is_active()]
    
    def needs_assessment(self) -> bool:
        if not self.next_assessment_date:
            return True
        return datetime.utcnow() >= self.next_assessment_date
    
    def get_top_risks(self, limit: int = 5) -> List[RiskFactor]:
        active_risks = [r for r in self.risk_factors if r.is_active()]
        sorted_risks = sorted(active_risks, key=lambda r: r.calculate_risk_score(), reverse=True)
        return sorted_risks[:limit]
    
    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "account_id": self.account_id,
            "org_id": self.org_id,
            "risk_factors": [r.to_dict() for r in self.risk_factors],
            "risk_factors_count": len(self.risk_factors),
            "active_risks_count": len([r for r in self.risk_factors if r.is_active()]),
            "overall_risk_score": self.calculate_overall_risk_score(),
            "risk_level": self.get_risk_level(),
            "critical_risks_count": len(self.get_critical_risks()),
            "risks_needing_review_count": len(self.get_risks_needing_review()),
            "competitive_threats": self.competitive_threats,
            "competitor_names": self.competitor_names,
            "churn_probability": self.churn_probability,
            "churn_indicators": self.churn_indicators,
            "last_assessment_date": self.last_assessment_date.isoformat() if self.last_assessment_date else None,
            "next_assessment_date": self.next_assessment_date.isoformat() if self.next_assessment_date else None,
            "needs_assessment": self.needs_assessment(),
            "notes": self.notes,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List
from enum import Enum


class StrategyPhase(str, Enum):
    DISCOVERY = "discovery"
    QUALIFICATION = "qualification"
    DEVELOPMENT = "development"
    EXPANSION = "expansion"
    RETENTION = "retention"
    RECOVERY = "recovery"


class AccountHealth(str, Enum):
    EXCELLENT = "excellent"
    GOOD = "good"
    ATTENTION = "attention"
    AT_RISK = "at_risk"
    CRITICAL = "critical"


@dataclass
class AccountStrategy:
    id: Optional[int] = None
    account_id: int = 0
    org_id: int = 0
    
    phase: StrategyPhase = StrategyPhase.DISCOVERY
    health: AccountHealth = AccountHealth.GOOD
    
    vision: str = ""
    main_objective: str = ""
    value_proposition: str = ""
    competitive_positioning: str = ""
    
    strengths: List[str] = field(default_factory=list)
    weaknesses: List[str] = field(default_factory=list)
    opportunities: List[str] = field(default_factory=list)
    threats: List[str] = field(default_factory=list)
    
    key_success_factors: List[str] = field(default_factory=list)
    differentiation_points: List[str] = field(default_factory=list)
    
    target_wallet_share: float = 0.0
    current_wallet_share: float = 0.0
    
    next_review_date: Optional[datetime] = None
    last_updated: Optional[datetime] = None
    created_at: Optional[datetime] = None
    
    def calculate_health_score(self) -> int:
        score = 50
        
        if self.vision:
            score += 5
        if self.main_objective:
            score += 10
        if self.value_proposition:
            score += 10
        if len(self.strengths) > 0:
            score += 5
        if len(self.opportunities) > 0:
            score += 5
        if len(self.key_success_factors) > 0:
            score += 5
        if self.target_wallet_share > 0:
            score += 5
        if self.current_wallet_share > 0:
            wallet_progress = min(self.current_wallet_share / self.target_wallet_share, 1.0) if self.target_wallet_share > 0 else 0
            score += int(wallet_progress * 5)
        
        return min(score, 100)
    
    def get_health_from_score(self, score: int) -> AccountHealth:
        if score >= 85:
            return AccountHealth.EXCELLENT
        elif score >= 70:
            return AccountHealth.GOOD
        elif score >= 50:
            return AccountHealth.ATTENTION
        elif score >= 30:
            return AccountHealth.AT_RISK
        else:
            return AccountHealth.CRITICAL
    
    def update_health(self) -> None:
        score = self.calculate_health_score()
        self.health = self.get_health_from_score(score)
    
    def is_stagnant(self, days_threshold: int = 30) -> bool:
        if not self.last_updated:
            return True
        days_since_update = (datetime.utcnow() - self.last_updated).days
        return days_since_update > days_threshold
    
    def needs_review(self) -> bool:
        if not self.next_review_date:
            return True
        return datetime.utcnow() >= self.next_review_date
    
    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "account_id": self.account_id,
            "org_id": self.org_id,
            "phase": self.phase.value,
            "health": self.health.value,
            "vision": self.vision,
            "main_objective": self.main_objective,
            "value_proposition": self.value_proposition,
            "competitive_positioning": self.competitive_positioning,
            "strengths": self.strengths,
            "weaknesses": self.weaknesses,
            "opportunities": self.opportunities,
            "threats": self.threats,
            "key_success_factors": self.key_success_factors,
            "differentiation_points": self.differentiation_points,
            "target_wallet_share": self.target_wallet_share,
            "current_wallet_share": self.current_wallet_share,
            "next_review_date": self.next_review_date.isoformat() if self.next_review_date else None,
            "last_updated": self.last_updated.isoformat() if self.last_updated else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "AccountStrategy":
        return cls(
            id=data.get("id"),
            account_id=data.get("account_id", 0),
            org_id=data.get("org_id", 0),
            phase=StrategyPhase(data.get("phase", "discovery")),
            health=AccountHealth(data.get("health", "good")),
            vision=data.get("vision", ""),
            main_objective=data.get("main_objective", ""),
            value_proposition=data.get("value_proposition", ""),
            competitive_positioning=data.get("competitive_positioning", ""),
            strengths=data.get("strengths", []),
            weaknesses=data.get("weaknesses", []),
            opportunities=data.get("opportunities", []),
            threats=data.get("threats", []),
            key_success_factors=data.get("key_success_factors", []),
            differentiation_points=data.get("differentiation_points", []),
            target_wallet_share=data.get("target_wallet_share", 0.0),
            current_wallet_share=data.get("current_wallet_share", 0.0),
            next_review_date=datetime.fromisoformat(data["next_review_date"]) if data.get("next_review_date") else None,
            last_updated=datetime.fromisoformat(data["last_updated"]) if data.get("last_updated") else None,
            created_at=datetime.fromisoformat(data["created_at"]) if data.get("created_at") else None,
        )

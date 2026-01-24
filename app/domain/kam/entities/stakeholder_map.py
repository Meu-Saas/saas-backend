from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List
from enum import Enum


class StakeholderRole(str, Enum):
    DECISION_MAKER = "decision_maker"
    INFLUENCER = "influencer"
    CHAMPION = "champion"
    BLOCKER = "blocker"
    USER = "user"
    TECHNICAL = "technical"
    ECONOMIC = "economic"
    COACH = "coach"


class StakeholderSentiment(str, Enum):
    STRONG_ADVOCATE = "strong_advocate"
    ADVOCATE = "advocate"
    NEUTRAL = "neutral"
    SKEPTIC = "skeptic"
    OPPONENT = "opponent"


class EngagementLevel(str, Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    NONE = "none"


@dataclass
class Stakeholder:
    id: Optional[int] = None
    contact_id: Optional[int] = None
    account_id: int = 0
    org_id: int = 0
    
    name: str = ""
    title: str = ""
    department: str = ""
    email: Optional[str] = None
    phone: Optional[str] = None
    
    role: StakeholderRole = StakeholderRole.USER
    sentiment: StakeholderSentiment = StakeholderSentiment.NEUTRAL
    engagement_level: EngagementLevel = EngagementLevel.LOW
    
    influence_score: int = 5
    accessibility_score: int = 5
    
    interests: List[str] = field(default_factory=list)
    pain_points: List[str] = field(default_factory=list)
    goals: List[str] = field(default_factory=list)
    
    relationship_strategy: str = ""
    next_action: str = ""
    notes: str = ""
    
    last_contact_date: Optional[datetime] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    def calculate_priority_score(self) -> int:
        role_weights = {
            StakeholderRole.DECISION_MAKER: 10,
            StakeholderRole.ECONOMIC: 9,
            StakeholderRole.CHAMPION: 8,
            StakeholderRole.INFLUENCER: 7,
            StakeholderRole.TECHNICAL: 6,
            StakeholderRole.COACH: 5,
            StakeholderRole.USER: 4,
            StakeholderRole.BLOCKER: 3,
        }
        
        sentiment_weights = {
            StakeholderSentiment.STRONG_ADVOCATE: 5,
            StakeholderSentiment.ADVOCATE: 4,
            StakeholderSentiment.NEUTRAL: 3,
            StakeholderSentiment.SKEPTIC: 2,
            StakeholderSentiment.OPPONENT: 1,
        }
        
        role_score = role_weights.get(self.role, 5)
        sentiment_score = sentiment_weights.get(self.sentiment, 3)
        
        priority = (role_score * 0.4) + (self.influence_score * 0.3) + (sentiment_score * 0.2) + (self.accessibility_score * 0.1)
        return int(priority * 10)
    
    def needs_attention(self, days_threshold: int = 14) -> bool:
        if not self.last_contact_date:
            return True
        days_since_contact = (datetime.utcnow() - self.last_contact_date).days
        
        if self.role in [StakeholderRole.DECISION_MAKER, StakeholderRole.CHAMPION]:
            return days_since_contact > days_threshold // 2
        return days_since_contact > days_threshold
    
    def is_at_risk(self) -> bool:
        return self.sentiment in [StakeholderSentiment.SKEPTIC, StakeholderSentiment.OPPONENT]
    
    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "contact_id": self.contact_id,
            "account_id": self.account_id,
            "org_id": self.org_id,
            "name": self.name,
            "title": self.title,
            "department": self.department,
            "email": self.email,
            "phone": self.phone,
            "role": self.role.value,
            "sentiment": self.sentiment.value,
            "engagement_level": self.engagement_level.value,
            "influence_score": self.influence_score,
            "accessibility_score": self.accessibility_score,
            "interests": self.interests,
            "pain_points": self.pain_points,
            "goals": self.goals,
            "relationship_strategy": self.relationship_strategy,
            "next_action": self.next_action,
            "notes": self.notes,
            "last_contact_date": self.last_contact_date.isoformat() if self.last_contact_date else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "priority_score": self.calculate_priority_score(),
            "needs_attention": self.needs_attention(),
            "is_at_risk": self.is_at_risk(),
        }


@dataclass
class StakeholderMap:
    id: Optional[int] = None
    account_id: int = 0
    org_id: int = 0
    
    stakeholders: List[Stakeholder] = field(default_factory=list)
    
    coverage_target: int = 5
    
    notes: str = ""
    last_updated: Optional[datetime] = None
    created_at: Optional[datetime] = None
    
    def get_coverage_score(self) -> int:
        if not self.stakeholders:
            return 0
        
        has_decision_maker = any(s.role == StakeholderRole.DECISION_MAKER for s in self.stakeholders)
        has_champion = any(s.role == StakeholderRole.CHAMPION for s in self.stakeholders)
        has_technical = any(s.role == StakeholderRole.TECHNICAL for s in self.stakeholders)
        has_economic = any(s.role == StakeholderRole.ECONOMIC for s in self.stakeholders)
        
        score = 0
        if has_decision_maker:
            score += 30
        if has_champion:
            score += 25
        if has_economic:
            score += 25
        if has_technical:
            score += 20
        
        return min(score, 100)
    
    def get_engagement_score(self) -> int:
        if not self.stakeholders:
            return 0
        
        engagement_weights = {
            EngagementLevel.HIGH: 100,
            EngagementLevel.MEDIUM: 60,
            EngagementLevel.LOW: 30,
            EngagementLevel.NONE: 0,
        }
        
        total = sum(engagement_weights.get(s.engagement_level, 0) for s in self.stakeholders)
        return total // len(self.stakeholders)
    
    def get_sentiment_score(self) -> int:
        if not self.stakeholders:
            return 50
        
        sentiment_weights = {
            StakeholderSentiment.STRONG_ADVOCATE: 100,
            StakeholderSentiment.ADVOCATE: 75,
            StakeholderSentiment.NEUTRAL: 50,
            StakeholderSentiment.SKEPTIC: 25,
            StakeholderSentiment.OPPONENT: 0,
        }
        
        total = sum(sentiment_weights.get(s.sentiment, 50) for s in self.stakeholders)
        return total // len(self.stakeholders)
    
    def get_stakeholders_needing_attention(self) -> List[Stakeholder]:
        return [s for s in self.stakeholders if s.needs_attention()]
    
    def get_at_risk_stakeholders(self) -> List[Stakeholder]:
        return [s for s in self.stakeholders if s.is_at_risk()]
    
    def get_priority_stakeholders(self, limit: int = 5) -> List[Stakeholder]:
        sorted_stakeholders = sorted(self.stakeholders, key=lambda s: s.calculate_priority_score(), reverse=True)
        return sorted_stakeholders[:limit]
    
    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "account_id": self.account_id,
            "org_id": self.org_id,
            "stakeholders": [s.to_dict() for s in self.stakeholders],
            "coverage_target": self.coverage_target,
            "coverage_score": self.get_coverage_score(),
            "engagement_score": self.get_engagement_score(),
            "sentiment_score": self.get_sentiment_score(),
            "stakeholders_needing_attention": len(self.get_stakeholders_needing_attention()),
            "at_risk_count": len(self.get_at_risk_stakeholders()),
            "notes": self.notes,
            "last_updated": self.last_updated.isoformat() if self.last_updated else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List
from enum import Enum


class ObjectiveTimeframe(str, Enum):
    SHORT_TERM = "short_term"
    MEDIUM_TERM = "medium_term"
    LONG_TERM = "long_term"


class ObjectiveCategory(str, Enum):
    REVENUE = "revenue"
    RELATIONSHIP = "relationship"
    EXPANSION = "expansion"
    RETENTION = "retention"
    STRATEGIC = "strategic"
    OPERATIONAL = "operational"


class ObjectiveProgress(str, Enum):
    NOT_STARTED = "not_started"
    ON_TRACK = "on_track"
    AT_RISK = "at_risk"
    BEHIND = "behind"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


@dataclass
class AccountObjective:
    id: Optional[int] = None
    account_id: int = 0
    org_id: int = 0
    
    title: str = ""
    description: str = ""
    
    category: ObjectiveCategory = ObjectiveCategory.REVENUE
    timeframe: ObjectiveTimeframe = ObjectiveTimeframe.MEDIUM_TERM
    progress: ObjectiveProgress = ObjectiveProgress.NOT_STARTED
    
    target_value: float = 0.0
    current_value: float = 0.0
    unit: str = ""
    
    weight: int = 1
    
    start_date: Optional[datetime] = None
    target_date: Optional[datetime] = None
    completed_date: Optional[datetime] = None
    
    milestones: List[str] = field(default_factory=list)
    completed_milestones: List[str] = field(default_factory=list)
    
    dependencies: List[str] = field(default_factory=list)
    blockers: List[str] = field(default_factory=list)
    
    success_metrics: List[str] = field(default_factory=list)
    
    owner_id: Optional[int] = None
    owner_name: str = ""
    
    linked_stakeholder_ids: List[int] = field(default_factory=list)
    linked_action_ids: List[int] = field(default_factory=list)
    
    notes: str = ""
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    def get_progress_percentage(self) -> float:
        if self.target_value == 0:
            if self.milestones:
                return (len(self.completed_milestones) / len(self.milestones)) * 100
            return 0.0
        return min((self.current_value / self.target_value) * 100, 100.0)
    
    def calculate_progress_status(self) -> ObjectiveProgress:
        if self.progress == ObjectiveProgress.COMPLETED:
            return ObjectiveProgress.COMPLETED
        if self.progress == ObjectiveProgress.CANCELLED:
            return ObjectiveProgress.CANCELLED
        
        progress_pct = self.get_progress_percentage()
        
        if progress_pct == 0:
            return ObjectiveProgress.NOT_STARTED
        
        if not self.target_date or not self.start_date:
            if progress_pct >= 100:
                return ObjectiveProgress.COMPLETED
            return ObjectiveProgress.ON_TRACK
        
        now = datetime.utcnow()
        if now > self.target_date:
            if progress_pct >= 100:
                return ObjectiveProgress.COMPLETED
            return ObjectiveProgress.BEHIND
        
        total_duration = (self.target_date - self.start_date).days
        elapsed = (now - self.start_date).days
        
        if total_duration == 0:
            return ObjectiveProgress.ON_TRACK
        
        expected_progress = (elapsed / total_duration) * 100
        
        if progress_pct >= expected_progress:
            return ObjectiveProgress.ON_TRACK
        elif progress_pct >= expected_progress * 0.7:
            return ObjectiveProgress.AT_RISK
        else:
            return ObjectiveProgress.BEHIND
    
    def update_progress(self) -> None:
        self.progress = self.calculate_progress_status()
    
    def is_overdue(self) -> bool:
        if not self.target_date:
            return False
        return datetime.utcnow() > self.target_date and self.progress not in [ObjectiveProgress.COMPLETED, ObjectiveProgress.CANCELLED]
    
    def days_remaining(self) -> Optional[int]:
        if not self.target_date:
            return None
        delta = self.target_date - datetime.utcnow()
        return max(delta.days, 0)
    
    def get_milestone_progress(self) -> float:
        if not self.milestones:
            return 0.0
        return (len(self.completed_milestones) / len(self.milestones)) * 100
    
    def has_blockers(self) -> bool:
        return len(self.blockers) > 0
    
    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "account_id": self.account_id,
            "org_id": self.org_id,
            "title": self.title,
            "description": self.description,
            "category": self.category.value,
            "timeframe": self.timeframe.value,
            "progress": self.progress.value,
            "calculated_progress": self.calculate_progress_status().value,
            "target_value": self.target_value,
            "current_value": self.current_value,
            "unit": self.unit,
            "progress_percentage": self.get_progress_percentage(),
            "weight": self.weight,
            "start_date": self.start_date.isoformat() if self.start_date else None,
            "target_date": self.target_date.isoformat() if self.target_date else None,
            "completed_date": self.completed_date.isoformat() if self.completed_date else None,
            "is_overdue": self.is_overdue(),
            "days_remaining": self.days_remaining(),
            "milestones": self.milestones,
            "completed_milestones": self.completed_milestones,
            "milestone_progress": self.get_milestone_progress(),
            "dependencies": self.dependencies,
            "blockers": self.blockers,
            "has_blockers": self.has_blockers(),
            "success_metrics": self.success_metrics,
            "owner_id": self.owner_id,
            "owner_name": self.owner_name,
            "linked_stakeholder_ids": self.linked_stakeholder_ids,
            "linked_action_ids": self.linked_action_ids,
            "notes": self.notes,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "AccountObjective":
        return cls(
            id=data.get("id"),
            account_id=data.get("account_id", 0),
            org_id=data.get("org_id", 0),
            title=data.get("title", ""),
            description=data.get("description", ""),
            category=ObjectiveCategory(data.get("category", "revenue")),
            timeframe=ObjectiveTimeframe(data.get("timeframe", "medium_term")),
            progress=ObjectiveProgress(data.get("progress", "not_started")),
            target_value=data.get("target_value", 0.0),
            current_value=data.get("current_value", 0.0),
            unit=data.get("unit", ""),
            weight=data.get("weight", 1),
            start_date=datetime.fromisoformat(data["start_date"]) if data.get("start_date") else None,
            target_date=datetime.fromisoformat(data["target_date"]) if data.get("target_date") else None,
            completed_date=datetime.fromisoformat(data["completed_date"]) if data.get("completed_date") else None,
            milestones=data.get("milestones", []),
            completed_milestones=data.get("completed_milestones", []),
            dependencies=data.get("dependencies", []),
            blockers=data.get("blockers", []),
            success_metrics=data.get("success_metrics", []),
            owner_id=data.get("owner_id"),
            owner_name=data.get("owner_name", ""),
            linked_stakeholder_ids=data.get("linked_stakeholder_ids", []),
            linked_action_ids=data.get("linked_action_ids", []),
            notes=data.get("notes", ""),
            created_at=datetime.fromisoformat(data["created_at"]) if data.get("created_at") else None,
            updated_at=datetime.fromisoformat(data["updated_at"]) if data.get("updated_at") else None,
        )

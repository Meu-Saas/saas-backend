from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List
from enum import Enum


class ObjectiveStatus(str, Enum):
    NOT_STARTED = "not_started"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    BLOCKED = "blocked"
    CANCELLED = "cancelled"


class ObjectivePriority(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class ObjectiveType(str, Enum):
    REVENUE = "revenue"
    EXPANSION = "expansion"
    RETENTION = "retention"
    RELATIONSHIP = "relationship"
    STRATEGIC = "strategic"
    OPERATIONAL = "operational"


@dataclass
class GrowthObjective:
    id: Optional[int] = None
    growth_plan_id: Optional[int] = None
    account_id: int = 0
    org_id: int = 0
    
    title: str = ""
    description: str = ""
    
    objective_type: ObjectiveType = ObjectiveType.REVENUE
    priority: ObjectivePriority = ObjectivePriority.MEDIUM
    status: ObjectiveStatus = ObjectiveStatus.NOT_STARTED
    
    target_value: float = 0.0
    current_value: float = 0.0
    unit: str = ""
    
    start_date: Optional[datetime] = None
    target_date: Optional[datetime] = None
    completed_date: Optional[datetime] = None
    
    key_results: List[str] = field(default_factory=list)
    success_criteria: List[str] = field(default_factory=list)
    blockers: List[str] = field(default_factory=list)
    
    owner_id: Optional[int] = None
    owner_name: str = ""
    
    notes: str = ""
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    def get_progress_percentage(self) -> float:
        if self.target_value == 0:
            return 0.0
        return min((self.current_value / self.target_value) * 100, 100.0)
    
    def is_on_track(self) -> bool:
        if not self.target_date or not self.start_date:
            return True
        
        now = datetime.utcnow()
        if now > self.target_date:
            return self.status == ObjectiveStatus.COMPLETED
        
        total_duration = (self.target_date - self.start_date).days
        elapsed = (now - self.start_date).days
        
        if total_duration == 0:
            return True
        
        expected_progress = (elapsed / total_duration) * 100
        actual_progress = self.get_progress_percentage()
        
        return actual_progress >= expected_progress * 0.8
    
    def is_overdue(self) -> bool:
        if not self.target_date:
            return False
        return datetime.utcnow() > self.target_date and self.status not in [ObjectiveStatus.COMPLETED, ObjectiveStatus.CANCELLED]
    
    def days_remaining(self) -> Optional[int]:
        if not self.target_date:
            return None
        delta = self.target_date - datetime.utcnow()
        return max(delta.days, 0)
    
    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "growth_plan_id": self.growth_plan_id,
            "account_id": self.account_id,
            "org_id": self.org_id,
            "title": self.title,
            "description": self.description,
            "objective_type": self.objective_type.value,
            "priority": self.priority.value,
            "status": self.status.value,
            "target_value": self.target_value,
            "current_value": self.current_value,
            "unit": self.unit,
            "progress_percentage": self.get_progress_percentage(),
            "is_on_track": self.is_on_track(),
            "is_overdue": self.is_overdue(),
            "days_remaining": self.days_remaining(),
            "start_date": self.start_date.isoformat() if self.start_date else None,
            "target_date": self.target_date.isoformat() if self.target_date else None,
            "completed_date": self.completed_date.isoformat() if self.completed_date else None,
            "key_results": self.key_results,
            "success_criteria": self.success_criteria,
            "blockers": self.blockers,
            "owner_id": self.owner_id,
            "owner_name": self.owner_name,
            "notes": self.notes,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


@dataclass
class GrowthPlan:
    id: Optional[int] = None
    account_id: int = 0
    org_id: int = 0
    
    title: str = ""
    description: str = ""
    
    fiscal_year: int = 0
    quarter: Optional[int] = None
    
    revenue_target: float = 0.0
    current_revenue: float = 0.0
    
    expansion_target: float = 0.0
    current_expansion: float = 0.0
    
    objectives: List[GrowthObjective] = field(default_factory=list)
    
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    
    notes: str = ""
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    def get_revenue_progress(self) -> float:
        if self.revenue_target == 0:
            return 0.0
        return min((self.current_revenue / self.revenue_target) * 100, 100.0)
    
    def get_expansion_progress(self) -> float:
        if self.expansion_target == 0:
            return 0.0
        return min((self.current_expansion / self.expansion_target) * 100, 100.0)
    
    def get_objectives_completion_rate(self) -> float:
        if not self.objectives:
            return 0.0
        completed = sum(1 for o in self.objectives if o.status == ObjectiveStatus.COMPLETED)
        return (completed / len(self.objectives)) * 100
    
    def get_objectives_on_track_rate(self) -> float:
        if not self.objectives:
            return 100.0
        on_track = sum(1 for o in self.objectives if o.is_on_track())
        return (on_track / len(self.objectives)) * 100
    
    def get_overdue_objectives(self) -> List[GrowthObjective]:
        return [o for o in self.objectives if o.is_overdue()]
    
    def get_blocked_objectives(self) -> List[GrowthObjective]:
        return [o for o in self.objectives if o.status == ObjectiveStatus.BLOCKED]
    
    def get_priority_objectives(self, limit: int = 5) -> List[GrowthObjective]:
        priority_order = {
            ObjectivePriority.CRITICAL: 0,
            ObjectivePriority.HIGH: 1,
            ObjectivePriority.MEDIUM: 2,
            ObjectivePriority.LOW: 3,
        }
        active = [o for o in self.objectives if o.status in [ObjectiveStatus.NOT_STARTED, ObjectiveStatus.IN_PROGRESS]]
        sorted_objectives = sorted(active, key=lambda o: priority_order.get(o.priority, 2))
        return sorted_objectives[:limit]
    
    def calculate_overall_health(self) -> int:
        score = 0
        
        revenue_progress = self.get_revenue_progress()
        if revenue_progress >= 100:
            score += 30
        elif revenue_progress >= 75:
            score += 25
        elif revenue_progress >= 50:
            score += 15
        else:
            score += 5
        
        completion_rate = self.get_objectives_completion_rate()
        if completion_rate >= 80:
            score += 30
        elif completion_rate >= 60:
            score += 20
        elif completion_rate >= 40:
            score += 10
        else:
            score += 5
        
        on_track_rate = self.get_objectives_on_track_rate()
        if on_track_rate >= 80:
            score += 25
        elif on_track_rate >= 60:
            score += 15
        elif on_track_rate >= 40:
            score += 10
        else:
            score += 5
        
        blocked_count = len(self.get_blocked_objectives())
        if blocked_count == 0:
            score += 15
        elif blocked_count <= 2:
            score += 10
        else:
            score += 5
        
        return min(score, 100)
    
    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "account_id": self.account_id,
            "org_id": self.org_id,
            "title": self.title,
            "description": self.description,
            "fiscal_year": self.fiscal_year,
            "quarter": self.quarter,
            "revenue_target": self.revenue_target,
            "current_revenue": self.current_revenue,
            "revenue_progress": self.get_revenue_progress(),
            "expansion_target": self.expansion_target,
            "current_expansion": self.current_expansion,
            "expansion_progress": self.get_expansion_progress(),
            "objectives": [o.to_dict() for o in self.objectives],
            "objectives_count": len(self.objectives),
            "objectives_completion_rate": self.get_objectives_completion_rate(),
            "objectives_on_track_rate": self.get_objectives_on_track_rate(),
            "overdue_count": len(self.get_overdue_objectives()),
            "blocked_count": len(self.get_blocked_objectives()),
            "overall_health": self.calculate_overall_health(),
            "start_date": self.start_date.isoformat() if self.start_date else None,
            "end_date": self.end_date.isoformat() if self.end_date else None,
            "notes": self.notes,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

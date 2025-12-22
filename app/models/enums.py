from enum import Enum


class UserRole(str, Enum):
    ADMIN = "admin"
    KAM = "kam"
    GESTOR = "gestor"


class AccountStatus(str, Enum):
    ACTIVE = "active"
    AT_RISK = "at_risk"
    LOST = "lost"
    INACTIVE = "inactive"


class SupportLevel(str, Enum):
    SUPPORTER = "supporter"
    NEUTRAL = "neutral"
    OPPONENT = "opponent"


class RelationshipLevel(str, Enum):
    COLD = "cold"
    NEUTRAL = "neutral"
    GOOD = "good"
    SPONSOR = "sponsor"


class ActivityStatus(str, Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    RESCHEDULED = "rescheduled"


class KAMPlanStatus(str, Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    COMPLETED = "completed"
    ARCHIVED = "archived"


class KAMActionStatus(str, Enum):
    PLANNED = "planned"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class MaturityLevel(str, Enum):
    TACTICAL = "tactical"
    TRANSITIONING = "transitioning"
    STRATEGIC = "strategic"


class ImpactLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class PriorityLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class RiskType(str, Enum):
    FINANCIAL = "financial"
    POLITICAL = "political"
    TECHNICAL = "technical"
    OPERATIONAL = "operational"
    OTHER = "other"


class EngagementFrequency(str, Enum):
    WEEKLY = "weekly"
    BIWEEKLY = "biweekly"
    MONTHLY = "monthly"
    QUARTERLY = "quarterly"
    AD_HOC = "ad_hoc"


class EngagementStatus(str, Enum):
    PLANNED = "planned"
    COMPLETED = "completed"
    OVERDUE = "overdue"


class AnalysisStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class CustomFieldType(str, Enum):
    TEXT = "text"
    NUMBER = "number"
    DATE = "date"
    SELECT = "select"
    MULTISELECT = "multiselect"
    BOOLEAN = "boolean"


class EntityType(str, Enum):
    ACCOUNT = "account"
    CONTACT = "contact"
    OPPORTUNITY = "opportunity"
    ACTIVITY = "activity"


class AuditAction(str, Enum):
    CREATE = "create"
    UPDATE = "update"
    DELETE = "delete"

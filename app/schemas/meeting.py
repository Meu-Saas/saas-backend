from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class MeetingBase(BaseModel):
    account_id: str
    title: str
    meeting_date: datetime
    transcription: str
    participants: Optional[str] = None


class MeetingCreate(MeetingBase):
    pass


class Meeting(MeetingBase):
    id: str
    user_id: str
    created_at: datetime
    has_ai_analysis: bool = False
    
    class Config:
        from_attributes = True


class AIInsightBase(BaseModel):
    executive_summary: str
    meeting_context: str
    pain_points: List[str]
    suggested_solutions: List[str]
    next_steps: List[str]
    email_suggestion: str
    crm_update_summary: str


class AIInsight(AIInsightBase):
    id: str
    meeting_id: str
    created_at: datetime
    
    class Config:
        from_attributes = True

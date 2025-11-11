from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from typing import List
from datetime import datetime
import uuid
from app.schemas.meeting import MeetingCreate, Meeting, AIInsight
from app.schemas.user import User
from app.dependencies import get_current_user
from app.models.database import db
from app.services.ai_service import ai_service

router = APIRouter(prefix="/meetings", tags=["meetings"])


async def process_ai_analysis(meeting_id: str, transcription: str, account_name: str, meeting_title: str):
    try:
        analysis = await ai_service.analyze_meeting(transcription, account_name, meeting_title)
        
        insight_id = str(uuid.uuid4())
        insight = {
            "id": insight_id,
            "meeting_id": meeting_id,
            "executive_summary": analysis["executive_summary"],
            "meeting_context": analysis["meeting_context"],
            "pain_points": analysis["pain_points"],
            "suggested_solutions": analysis["suggested_solutions"],
            "next_steps": analysis["next_steps"],
            "email_suggestion": analysis["email_suggestion"],
            "crm_update_summary": analysis["crm_update_summary"],
            "created_at": datetime.utcnow()
        }
        
        db.ai_insights[insight_id] = insight
        
        meeting = db.meetings.get(meeting_id)
        if meeting:
            meeting["has_ai_analysis"] = True
            
    except Exception as e:
        print(f"Error processing AI analysis: {e}")


@router.post("", response_model=Meeting, status_code=status.HTTP_201_CREATED)
async def create_meeting(
    meeting_data: MeetingCreate,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user)
):
    account = db.accounts.get(meeting_data.account_id)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    if account["user_id"] != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    meeting_id = str(uuid.uuid4())
    
    meeting = {
        "id": meeting_id,
        "user_id": current_user.id,
        "account_id": meeting_data.account_id,
        "title": meeting_data.title,
        "meeting_date": meeting_data.meeting_date,
        "transcription": meeting_data.transcription,
        "participants": meeting_data.participants,
        "created_at": datetime.utcnow(),
        "has_ai_analysis": False
    }
    
    db.meetings[meeting_id] = meeting
    
    background_tasks.add_task(
        process_ai_analysis,
        meeting_id,
        meeting_data.transcription,
        account["name"],
        meeting_data.title
    )
    
    return Meeting(**meeting)


@router.get("", response_model=List[Meeting])
async def get_meetings(current_user: User = Depends(get_current_user)):
    user_meetings = [
        Meeting(**meeting)
        for meeting in db.meetings.values()
        if meeting["user_id"] == current_user.id
    ]
    return sorted(user_meetings, key=lambda x: x.meeting_date, reverse=True)


@router.get("/{meeting_id}", response_model=Meeting)
async def get_meeting(
    meeting_id: str,
    current_user: User = Depends(get_current_user)
):
    meeting = db.meetings.get(meeting_id)
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")
    if meeting["user_id"] != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    return Meeting(**meeting)


@router.get("/{meeting_id}/insights", response_model=AIInsight)
async def get_meeting_insights(
    meeting_id: str,
    current_user: User = Depends(get_current_user)
):
    meeting = db.meetings.get(meeting_id)
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")
    if meeting["user_id"] != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    insight = None
    for ins in db.ai_insights.values():
        if ins["meeting_id"] == meeting_id:
            insight = ins
            break
    
    if not insight:
        raise HTTPException(status_code=404, detail="AI insights not yet available")
    
    return AIInsight(**insight)


@router.get("/account/{account_id}", response_model=List[Meeting])
async def get_account_meetings(
    account_id: str,
    current_user: User = Depends(get_current_user)
):
    account = db.accounts.get(account_id)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    if account["user_id"] != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    meetings = [
        Meeting(**meeting)
        for meeting in db.meetings.values()
        if meeting["account_id"] == account_id
    ]
    return sorted(meetings, key=lambda x: x.meeting_date, reverse=True)

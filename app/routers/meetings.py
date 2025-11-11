from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks, UploadFile, File, Form
from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel
from app.schemas.user import User
from app.dependencies import get_current_user
from app.core.database import db
from app.services.ai_meeting_service import ai_meeting_service
from app.core.config import settings
import logging
import os
import tempfile

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/meetings", tags=["meetings"])


class MeetingCreate(BaseModel):
    account_id: int
    title: str
    meeting_date: datetime
    transcript_text: Optional[str] = None


class MeetingResponse(BaseModel):
    id: int
    user_id: int
    account_id: Optional[int]
    title: str
    meeting_date: datetime
    transcript_text: Optional[str]
    executive_summary: Optional[str]
    context: Optional[str]
    pain_points: Optional[str]
    opportunities: Optional[str]
    suggested_solutions: Optional[str]
    next_steps: Optional[str]
    email_suggestion: Optional[str]
    analysis_status: str
    created_at: datetime


async def process_ai_analysis_background(meeting_id: int, transcript: str):
    """Background task to process AI analysis"""
    try:
        async with db.acquire() as conn:
            await conn.execute(
                "UPDATE meetings SET analysis_status = 'processing' WHERE id = $1",
                meeting_id
            )
        
        analysis = await ai_meeting_service.analyze_meeting(transcript)
        
        if analysis:
            async with db.acquire() as conn:
                await conn.execute(
                    """
                    UPDATE meetings SET
                        executive_summary = $1,
                        context = $2,
                        pain_points = $3,
                        opportunities = $4,
                        suggested_solutions = $5,
                        next_steps = $6,
                        email_suggestion = $7,
                        analysis_status = 'completed'
                    WHERE id = $8
                    """,
                    analysis['executive_summary'],
                    analysis['context'],
                    analysis['pain_points'],
                    analysis['opportunities'],
                    analysis['suggested_solutions'],
                    analysis['next_steps'],
                    analysis['email_suggestion'],
                    meeting_id
                )
            logger.info(f"AI analysis completed for meeting {meeting_id}")
        else:
            async with db.acquire() as conn:
                await conn.execute(
                    "UPDATE meetings SET analysis_status = 'failed' WHERE id = $1",
                    meeting_id
                )
            logger.error(f"AI analysis failed for meeting {meeting_id}")
    except Exception as e:
        logger.error(f"Error in background AI analysis: {e}")
        try:
            async with db.acquire() as conn:
                await conn.execute(
                    "UPDATE meetings SET analysis_status = 'failed' WHERE id = $1",
                    meeting_id
                )
        except:
            pass


@router.post("/analyze", response_model=MeetingResponse, status_code=status.HTTP_201_CREATED)
async def analyze_meeting(
    background_tasks: BackgroundTasks,
    title: str = Form(...),
    meeting_date: str = Form(...),
    account_id: Optional[int] = Form(None),
    transcript_text: Optional[str] = Form(None),
    audio_file: Optional[UploadFile] = File(None),
    current_user: User = Depends(get_current_user)
):
    """Create meeting with AI analysis - accepts audio file or text transcript"""
    
    if not transcript_text and not audio_file:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Forneça um arquivo de áudio ou transcrição de texto"
        )
    
    if audio_file:
        if audio_file.size and audio_file.size > settings.MAX_UPLOAD_SIZE:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=f"Arquivo muito grande. Tamanho máximo: {settings.MAX_UPLOAD_SIZE / (1024*1024)}MB"
            )
        
        file_ext = os.path.splitext(audio_file.filename)[1].lower()
        if file_ext not in settings.ALLOWED_AUDIO_EXTENSIONS:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Formato de áudio não suportado. Formatos aceitos: {', '.join(settings.ALLOWED_AUDIO_EXTENSIONS)}"
            )
    
    transcript = transcript_text
    
    if audio_file and not transcript:
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(audio_file.filename)[1]) as tmp_file:
            content = await audio_file.read()
            tmp_file.write(content)
            tmp_file_path = tmp_file.name
        
        try:
            transcript = await ai_meeting_service.transcribe_audio(tmp_file_path)
            if not transcript:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Erro ao transcrever áudio"
                )
        finally:
            try:
                os.unlink(tmp_file_path)
            except:
                pass
    
    try:
        meeting_date_dt = datetime.fromisoformat(meeting_date.replace('Z', '+00:00'))
    except:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Formato de data inválido"
        )
    
    async with db.acquire() as conn:
        meeting = await conn.fetchrow(
            """
            INSERT INTO meetings (user_id, account_id, title, meeting_date, transcript_text, analysis_status)
            VALUES ($1, $2, $3, $4, $5, 'pending')
            RETURNING id, user_id, account_id, title, meeting_date, transcript_text, 
                      executive_summary, context, pain_points, opportunities, 
                      suggested_solutions, next_steps, email_suggestion, analysis_status, created_at
            """,
            current_user.id, account_id, title, meeting_date_dt, transcript
        )
    
    background_tasks.add_task(process_ai_analysis_background, meeting['id'], transcript)
    
    return MeetingResponse(**dict(meeting))


@router.get("", response_model=List[MeetingResponse])
async def get_meetings(current_user: User = Depends(get_current_user)):
    """Get all meetings for current user"""
    async with db.acquire() as conn:
        meetings = await conn.fetch(
            """
            SELECT id, user_id, account_id, title, meeting_date, transcript_text,
                   executive_summary, context, pain_points, opportunities,
                   suggested_solutions, next_steps, email_suggestion, analysis_status, created_at
            FROM meetings
            WHERE user_id = $1
            ORDER BY meeting_date DESC
            """,
            current_user.id
        )
    
    return [MeetingResponse(**dict(m)) for m in meetings]


@router.get("/{meeting_id}", response_model=MeetingResponse)
async def get_meeting(
    meeting_id: int,
    current_user: User = Depends(get_current_user)
):
    """Get specific meeting"""
    async with db.acquire() as conn:
        meeting = await conn.fetchrow(
            """
            SELECT id, user_id, account_id, title, meeting_date, transcript_text,
                   executive_summary, context, pain_points, opportunities,
                   suggested_solutions, next_steps, email_suggestion, analysis_status, created_at
            FROM meetings
            WHERE id = $1 AND user_id = $2
            """,
            meeting_id, current_user.id
        )
    
    if not meeting:
        raise HTTPException(status_code=404, detail="Reunião não encontrada")
    
    return MeetingResponse(**dict(meeting))


@router.delete("/{meeting_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_meeting(
    meeting_id: int,
    current_user: User = Depends(get_current_user)
):
    """Delete meeting"""
    async with db.acquire() as conn:
        result = await conn.execute(
            "DELETE FROM meetings WHERE id = $1 AND user_id = $2",
            meeting_id, current_user.id
        )
    
    if result == "DELETE 0":
        raise HTTPException(status_code=404, detail="Reunião não encontrada")
    
    return None

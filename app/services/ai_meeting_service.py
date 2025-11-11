from openai import AsyncOpenAI
from app.core.config import settings
import logging
import json
from typing import Optional

logger = logging.getLogger(__name__)

class AIMeetingService:
    """Service for AI-powered meeting analysis using OpenAI"""
    
    def __init__(self):
        self.client = None
        if settings.OPENAI_API_KEY:
            try:
                self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
                logger.info("OpenAI client initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize OpenAI client: {e}")
        else:
            logger.warning("OPENAI_API_KEY not configured")
    
    async def transcribe_audio(self, audio_file_path: str) -> Optional[str]:
        """Transcribe audio file using Whisper API"""
        if not self.client:
            logger.warning("OpenAI API key not configured")
            return None
        
        try:
            with open(audio_file_path, "rb") as audio_file:
                transcript = await self.client.audio.transcriptions.create(
                    model=settings.WHISPER_MODEL,
                    file=audio_file,
                    language="pt"
                )
            
            return transcript.text
        except Exception as e:
            logger.error(f"Error transcribing audio: {e}")
            return None
    
    async def analyze_meeting(self, transcript: str) -> Optional[dict]:
        """Analyze meeting transcript using GPT"""
        if not self.client:
            logger.warning("OpenAI API key not configured, returning mock analysis")
            return self._get_mock_analysis()
        
        try:
            prompt = f"""Você é um assistente especializado em análise de reuniões de vendas B2B e Key Account Management.

Analise a seguinte transcrição de reunião e forneça uma análise estruturada em português brasileiro.

TRANSCRIÇÃO:
{transcript}

Forneça sua análise no seguinte formato JSON (responda APENAS com o JSON, sem texto adicional):
{{
    "executive_summary": "Resumo executivo da reunião em 2-3 frases",
    "context": "Contexto e objetivo da reunião",
    "pain_points": "Principais pontos de dor identificados do cliente",
    "opportunities": "Oportunidades de negócio identificadas",
    "suggested_solutions": "Soluções sugeridas baseadas nos pontos de dor",
    "next_steps": "Próximos passos recomendados",
    "email_suggestion": "Sugestão de email de follow-up para o cliente (texto completo do email)"
}}

Seja específico, objetivo e focado em ações práticas."""

            response = await self.client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": "Você é um especialista em análise de reuniões de vendas B2B."},
                    {"role": "user", "content": prompt}
                ],
                response_format={"type": "json_object"},
                temperature=0.7,
                max_tokens=2000
            )
            
            analysis = json.loads(response.choices[0].message.content)
            return analysis
        except Exception as e:
            logger.error(f"Error analyzing meeting: {type(e).__name__}: {str(e)}")
            import traceback
            logger.error(f"Traceback: {traceback.format_exc()}")
            return self._get_mock_analysis()
    
    def _get_mock_analysis(self) -> dict:
        """Return mock analysis when OpenAI is not configured"""
        return {
            "executive_summary": "Análise de IA não disponível. Configure OPENAI_API_KEY para habilitar análises automáticas.",
            "context": "Reunião com cliente para discussão de necessidades e oportunidades.",
            "pain_points": "Pontos de dor não identificados automaticamente. Análise manual necessária.",
            "opportunities": "Oportunidades não identificadas automaticamente. Análise manual necessária.",
            "suggested_solutions": "Soluções não sugeridas automaticamente. Análise manual necessária.",
            "next_steps": "1. Configurar OPENAI_API_KEY\n2. Reprocessar reunião para análise automática",
            "email_suggestion": "Olá,\n\nObrigado pela reunião de hoje. Estou processando nossas discussões e entrarei em contato em breve com próximos passos.\n\nAtenciosamente"
        }

ai_meeting_service = AIMeetingService()

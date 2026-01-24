from typing import Dict, Any, Optional
import logging

from ..adapters.openai_adapter import OpenAIAdapter, openai_adapter
from ..pipelines.meeting_summary import MeetingSummaryPipeline
from ..pipelines.pain_points_extraction import PainPointsExtractionPipeline
from ..pipelines.next_steps_generation import NextStepsGenerationPipeline
from ..pipelines.followup_email_generation import FollowupEmailGenerationPipeline
from ..pipelines.account_health_analysis import AccountHealthAnalysisPipeline
from ..pipelines.growth_opportunity_detection import GrowthOpportunityDetectionPipeline
from ..pipelines.kam_meeting_post_process import KAMMeetingPostProcessPipeline
from ..pipelines.base_pipeline import PipelineResult

logger = logging.getLogger(__name__)


class AIOrchestrator:
    """
    Central orchestrator for all AI operations in KAM OS.
    
    This service provides a unified interface to all AI pipelines,
    ensuring consistent error handling, logging, and result formatting.
    
    The orchestrator is the only entry point for AI operations from
    the application layer, keeping AI logic decoupled from routers.
    """
    
    def __init__(self, adapter: Optional[OpenAIAdapter] = None):
        self.adapter = adapter or openai_adapter
        self._initialize_pipelines()
    
    def _initialize_pipelines(self) -> None:
        self.meeting_summary = MeetingSummaryPipeline(self.adapter)
        self.pain_points = PainPointsExtractionPipeline(self.adapter)
        self.next_steps = NextStepsGenerationPipeline(self.adapter)
        self.followup_email = FollowupEmailGenerationPipeline(self.adapter)
        self.account_health = AccountHealthAnalysisPipeline(self.adapter)
        self.growth_opportunity = GrowthOpportunityDetectionPipeline(self.adapter)
        self.kam_meeting_post_process = KAMMeetingPostProcessPipeline(self.adapter)
    
    def is_available(self) -> bool:
        return self.adapter.is_available()
    
    async def analyze_meeting(
        self,
        transcript: str,
        account_name: str = "",
        segment: str = "",
        status: str = "",
        main_objective: str = "",
    ) -> PipelineResult:
        """Analyze a meeting transcript and extract insights."""
        logger.info(f"Analyzing meeting for account: {account_name}")
        return await self.meeting_summary.execute(
            transcript=transcript,
            account_name=account_name,
            segment=segment,
            status=status,
            main_objective=main_objective,
        )
    
    async def extract_pain_points(
        self,
        content: str,
        segment: str = "",
        company_size: str = "",
    ) -> PipelineResult:
        """Extract pain points from content (meeting transcript, notes, etc)."""
        logger.info("Extracting pain points from content")
        return await self.pain_points.execute(
            content=content,
            segment=segment,
            company_size=company_size,
        )
    
    async def generate_next_steps(
        self,
        account_name: str = "",
        current_phase: str = "",
        main_objective: str = "",
        relationship_health: str = "",
        last_interaction_summary: str = "",
        stakeholders_summary: str = "",
        risks_summary: str = "",
        opportunities_summary: str = "",
    ) -> PipelineResult:
        """Generate recommended next steps for an account."""
        logger.info(f"Generating next steps for account: {account_name}")
        return await self.next_steps.execute(
            account_name=account_name,
            current_phase=current_phase,
            main_objective=main_objective,
            relationship_health=relationship_health,
            last_interaction_summary=last_interaction_summary,
            stakeholders_summary=stakeholders_summary,
            risks_summary=risks_summary,
            opportunities_summary=opportunities_summary,
        )
    
    async def generate_followup_email(
        self,
        meeting_date: str = "",
        participants: str = "",
        meeting_summary: str = "",
        key_points: str = "",
        commitments: str = "",
        next_steps: str = "",
        sender_name: str = "",
        sender_title: str = "",
        sender_company: str = "",
        recipient_name: str = "",
        recipient_title: str = "",
    ) -> PipelineResult:
        """Generate a follow-up email after a meeting."""
        logger.info(f"Generating follow-up email for: {recipient_name}")
        return await self.followup_email.execute(
            meeting_date=meeting_date,
            participants=participants,
            meeting_summary=meeting_summary,
            key_points=key_points,
            commitments=commitments,
            next_steps=next_steps,
            sender_name=sender_name,
            sender_title=sender_title,
            sender_company=sender_company,
            recipient_name=recipient_name,
            recipient_title=recipient_title,
        )
    
    async def analyze_account_health(
        self,
        account_name: str = "",
        customer_tenure: str = "",
        current_revenue: str = "",
        potential_revenue: str = "",
        wallet_share: float = 0.0,
        last_interaction_date: str = "",
        interaction_frequency: int = 0,
        stakeholders_count: int = 0,
        engaged_stakeholders_count: int = 0,
        satisfaction_score: str = "",
        open_tickets: int = 0,
        avg_response_time: str = "",
        open_opportunities: int = 0,
        pipeline_value: str = "",
        identified_risks: str = "",
        recent_history: str = "",
    ) -> PipelineResult:
        """Analyze the health of an account based on multiple indicators."""
        logger.info(f"Analyzing health for account: {account_name}")
        return await self.account_health.execute(
            account_name=account_name,
            customer_tenure=customer_tenure,
            current_revenue=current_revenue,
            potential_revenue=potential_revenue,
            wallet_share=wallet_share,
            last_interaction_date=last_interaction_date,
            interaction_frequency=interaction_frequency,
            stakeholders_count=stakeholders_count,
            engaged_stakeholders_count=engaged_stakeholders_count,
            satisfaction_score=satisfaction_score,
            open_tickets=open_tickets,
            avg_response_time=avg_response_time,
            open_opportunities=open_opportunities,
            pipeline_value=pipeline_value,
            identified_risks=identified_risks,
            recent_history=recent_history,
        )
    
    async def detect_growth_opportunities(
        self,
        account_name: str = "",
        segment: str = "",
        company_size: str = "",
        current_revenue: str = "",
        current_products: str = "",
        current_wallet_share: float = 0.0,
        potential_wallet_share: float = 0.0,
        wallet_share_gap: float = 0.0,
        stakeholders_info: str = "",
        purchase_history: str = "",
        recent_interactions: str = "",
        market_signals: str = "",
    ) -> PipelineResult:
        """Detect growth opportunities for an account."""
        logger.info(f"Detecting growth opportunities for account: {account_name}")
        return await self.growth_opportunity.execute(
            account_name=account_name,
            segment=segment,
            company_size=company_size,
            current_revenue=current_revenue,
            current_products=current_products,
            current_wallet_share=current_wallet_share,
            potential_wallet_share=potential_wallet_share,
            wallet_share_gap=wallet_share_gap,
            stakeholders_info=stakeholders_info,
            purchase_history=purchase_history,
            recent_interactions=recent_interactions,
            market_signals=market_signals,
        )
    
    async def process_meeting_complete(
        self,
        transcript: str,
        account_name: str = "",
        segment: str = "",
        status: str = "",
        main_objective: str = "",
        current_phase: str = "",
        relationship_health: str = "",
        stakeholders_summary: str = "",
        risks_summary: str = "",
        opportunities_summary: str = "",
        meeting_date: str = "",
        participants: str = "",
        sender_name: str = "",
        sender_title: str = "",
        sender_company: str = "",
        recipient_name: str = "",
        recipient_title: str = "",
        generate_email: bool = True,
    ) -> PipelineResult:
        """
        Complete KAM meeting post-processing pipeline.
        
        This is the main orchestrated pipeline that:
        1. Analyzes the meeting transcript
        2. Extracts pain points
        3. Generates next steps
        4. Optionally generates a follow-up email
        
        Returns consolidated insights and recommended actions.
        """
        logger.info(f"Starting complete meeting post-process for account: {account_name}")
        return await self.kam_meeting_post_process.execute(
            transcript=transcript,
            account_name=account_name,
            segment=segment,
            status=status,
            main_objective=main_objective,
            current_phase=current_phase,
            relationship_health=relationship_health,
            stakeholders_summary=stakeholders_summary,
            risks_summary=risks_summary,
            opportunities_summary=opportunities_summary,
            meeting_date=meeting_date,
            participants=participants,
            sender_name=sender_name,
            sender_title=sender_title,
            sender_company=sender_company,
            recipient_name=recipient_name,
            recipient_title=recipient_title,
            generate_email=generate_email,
        )
    
    async def transcribe_audio(
        self,
        audio_file_path: str,
        language: str = "pt",
    ) -> Optional[str]:
        """Transcribe an audio file to text."""
        logger.info(f"Transcribing audio file: {audio_file_path}")
        return await self.adapter.transcribe_audio(audio_file_path, language)


ai_orchestrator = AIOrchestrator()

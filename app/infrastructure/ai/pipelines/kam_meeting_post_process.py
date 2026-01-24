from typing import Dict, Any, Optional
import time
import logging

from .base_pipeline import BasePipeline, PipelineResult
from .meeting_summary import MeetingSummaryPipeline
from .pain_points_extraction import PainPointsExtractionPipeline
from .next_steps_generation import NextStepsGenerationPipeline
from .followup_email_generation import FollowupEmailGenerationPipeline
from ..adapters.base_adapter import BaseAIAdapter

logger = logging.getLogger(__name__)


class KAMMeetingPostProcessPipeline(BasePipeline):
    """
    Orchestrated pipeline that processes a meeting through multiple stages:
    1. Meeting Summary & Analysis
    2. Pain Points Extraction
    3. Next Steps Generation
    4. Follow-up Email Generation
    
    This is the main KAM flow pipeline that transforms a meeting into actionable intelligence.
    """
    
    def __init__(self, adapter: BaseAIAdapter):
        super().__init__(adapter)
        self.meeting_summary_pipeline = MeetingSummaryPipeline(adapter)
        self.pain_points_pipeline = PainPointsExtractionPipeline(adapter)
        self.next_steps_pipeline = NextStepsGenerationPipeline(adapter)
        self.followup_email_pipeline = FollowupEmailGenerationPipeline(adapter)
    
    async def execute(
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
        **kwargs
    ) -> PipelineResult:
        start_time = time.time()
        
        results = {
            "meeting_analysis": None,
            "pain_points": None,
            "next_steps": None,
            "followup_email": None,
            "pipeline_stages": [],
        }
        
        try:
            logger.info(f"Starting KAM Meeting Post-Process for account: {account_name}")
            
            meeting_result = await self.meeting_summary_pipeline.execute(
                transcript=transcript,
                account_name=account_name,
                segment=segment,
                status=status,
                main_objective=main_objective,
            )
            
            results["pipeline_stages"].append({
                "stage": "meeting_analysis",
                "success": meeting_result.success,
                "execution_time_ms": meeting_result.execution_time_ms,
            })
            
            if not meeting_result.success:
                execution_time = int((time.time() - start_time) * 1000)
                return self._create_error_result(
                    f"Meeting analysis failed: {meeting_result.error}",
                    execution_time
                )
            
            results["meeting_analysis"] = meeting_result.data
            
            pain_points_result = await self.pain_points_pipeline.execute(
                content=transcript,
                segment=segment,
                company_size=kwargs.get("company_size", ""),
            )
            
            results["pipeline_stages"].append({
                "stage": "pain_points",
                "success": pain_points_result.success,
                "execution_time_ms": pain_points_result.execution_time_ms,
            })
            
            if pain_points_result.success:
                results["pain_points"] = pain_points_result.data
            
            meeting_summary = meeting_result.data.get("executive_summary", "")
            next_steps_from_meeting = meeting_result.data.get("next_steps", [])
            
            next_steps_result = await self.next_steps_pipeline.execute(
                account_name=account_name,
                current_phase=current_phase or status,
                main_objective=main_objective,
                relationship_health=relationship_health or meeting_result.data.get("relationship_health_indicator", ""),
                last_interaction_summary=meeting_summary,
                stakeholders_summary=stakeholders_summary or self._format_stakeholder_insights(meeting_result.data),
                risks_summary=risks_summary or self._format_risk_signals(meeting_result.data),
                opportunities_summary=opportunities_summary or self._format_opportunities(meeting_result.data),
            )
            
            results["pipeline_stages"].append({
                "stage": "next_steps",
                "success": next_steps_result.success,
                "execution_time_ms": next_steps_result.execution_time_ms,
            })
            
            if next_steps_result.success:
                results["next_steps"] = next_steps_result.data
            
            if generate_email and recipient_name:
                key_points = "\n".join(meeting_result.data.get("key_topics_discussed", []))
                commitments = self._format_commitments(meeting_result.data)
                next_steps_text = self._format_next_steps_for_email(
                    next_steps_result.data if next_steps_result.success else {"next_steps": next_steps_from_meeting}
                )
                
                email_result = await self.followup_email_pipeline.execute(
                    meeting_date=meeting_date,
                    participants=participants,
                    meeting_summary=meeting_summary,
                    key_points=key_points,
                    commitments=commitments,
                    next_steps=next_steps_text,
                    sender_name=sender_name,
                    sender_title=sender_title,
                    sender_company=sender_company,
                    recipient_name=recipient_name,
                    recipient_title=recipient_title,
                )
                
                results["pipeline_stages"].append({
                    "stage": "followup_email",
                    "success": email_result.success,
                    "execution_time_ms": email_result.execution_time_ms,
                })
                
                if email_result.success:
                    results["followup_email"] = email_result.data
            
            results["consolidated_insights"] = self._consolidate_insights(results)
            results["recommended_actions"] = self._extract_recommended_actions(results)
            results["account_updates"] = self._generate_account_updates(results)
            
            execution_time = int((time.time() - start_time) * 1000)
            pipeline_result = self._create_success_result(results, execution_time)
            self._log_execution(pipeline_result)
            
            logger.info(f"KAM Meeting Post-Process completed in {execution_time}ms")
            return pipeline_result
            
        except Exception as e:
            execution_time = int((time.time() - start_time) * 1000)
            logger.error(f"KAMMeetingPostProcessPipeline error: {e}")
            return self._create_error_result(str(e), execution_time)
    
    def _format_stakeholder_insights(self, meeting_data: Dict[str, Any]) -> str:
        insights = meeting_data.get("stakeholder_insights", [])
        if not insights:
            return "Sem insights de stakeholders"
        
        lines = []
        for insight in insights:
            name = insight.get("name", "Desconhecido")
            role = insight.get("role", "")
            sentiment = insight.get("sentiment", "")
            lines.append(f"- {name} ({role}): Sentimento {sentiment}")
        
        return "\n".join(lines)
    
    def _format_risk_signals(self, meeting_data: Dict[str, Any]) -> str:
        signals = meeting_data.get("risk_signals", [])
        if not signals:
            return "Nenhum sinal de risco identificado"
        
        return "\n".join([f"- {signal}" for signal in signals])
    
    def _format_opportunities(self, meeting_data: Dict[str, Any]) -> str:
        opportunities = meeting_data.get("opportunities", [])
        if not opportunities:
            return "Nenhuma oportunidade identificada"
        
        lines = []
        for opp in opportunities:
            desc = opp.get("description", "")
            value = opp.get("potential_value", "")
            lines.append(f"- {desc} (Valor: {value})")
        
        return "\n".join(lines)
    
    def _format_commitments(self, meeting_data: Dict[str, Any]) -> str:
        commitments = meeting_data.get("commitments_made", [])
        if not commitments:
            return "Nenhum compromisso registrado"
        
        lines = []
        for commitment in commitments:
            by = commitment.get("by", "")
            desc = commitment.get("commitment", "")
            deadline = commitment.get("deadline", "")
            lines.append(f"- {by}: {desc} (Prazo: {deadline})")
        
        return "\n".join(lines)
    
    def _format_next_steps_for_email(self, next_steps_data: Dict[str, Any]) -> str:
        steps = next_steps_data.get("next_steps", [])
        if not steps:
            return "Próximos passos a definir"
        
        lines = []
        for step in steps[:5]:
            if isinstance(step, dict):
                action = step.get("action", "")
                deadline = step.get("suggested_deadline", step.get("deadline_suggestion", ""))
                lines.append(f"- {action} ({deadline})")
            else:
                lines.append(f"- {step}")
        
        return "\n".join(lines)
    
    def _consolidate_insights(self, results: Dict[str, Any]) -> Dict[str, Any]:
        meeting = results.get("meeting_analysis", {}) or {}
        pain_points = results.get("pain_points", {}) or {}
        
        return {
            "executive_summary": meeting.get("executive_summary", ""),
            "relationship_trend": meeting.get("relationship_health_indicator", "stable"),
            "follow_up_urgency": meeting.get("follow_up_urgency", "within_week"),
            "total_pain_points": pain_points.get("pain_summary", {}).get("total_identified", 0),
            "critical_pain_points": pain_points.get("pain_summary", {}).get("critical_count", 0),
            "opportunities_count": len(meeting.get("opportunities", [])),
            "risks_count": len(meeting.get("risk_signals", [])),
            "stakeholders_analyzed": len(meeting.get("stakeholder_insights", [])),
        }
    
    def _extract_recommended_actions(self, results: Dict[str, Any]) -> list:
        actions = []
        
        next_steps = results.get("next_steps", {}) or {}
        for step in next_steps.get("next_steps", [])[:5]:
            if isinstance(step, dict):
                actions.append({
                    "action": step.get("action", ""),
                    "priority": step.get("priority", "medium"),
                    "type": step.get("type", "task"),
                    "deadline": step.get("suggested_deadline", ""),
                })
        
        meeting = results.get("meeting_analysis", {}) or {}
        for step in meeting.get("next_steps", []):
            if isinstance(step, dict) and len(actions) < 10:
                actions.append({
                    "action": step.get("action", ""),
                    "priority": step.get("priority", "medium"),
                    "type": "meeting_followup",
                    "deadline": step.get("deadline_suggestion", ""),
                })
        
        return actions
    
    def _generate_account_updates(self, results: Dict[str, Any]) -> Dict[str, Any]:
        meeting = results.get("meeting_analysis", {}) or {}
        pain_points = results.get("pain_points", {}) or {}
        
        return {
            "should_update_health": meeting.get("relationship_health_indicator") in ["declining", "improving"],
            "suggested_health_change": meeting.get("relationship_health_indicator", "stable"),
            "new_pain_points": pain_points.get("pain_points", []),
            "new_opportunities": meeting.get("opportunities", []),
            "new_risks": meeting.get("risk_signals", []),
            "stakeholder_updates": meeting.get("stakeholder_insights", []),
            "competitive_intelligence": meeting.get("competitive_mentions", []),
        }

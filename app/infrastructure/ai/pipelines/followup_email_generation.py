from typing import Dict, Any
import time
import logging

from .base_pipeline import BasePipeline, PipelineResult
from ..adapters.base_adapter import BaseAIAdapter
from ..prompts.followup_email import FOLLOWUP_EMAIL_PROMPT, FOLLOWUP_EMAIL_SYSTEM

logger = logging.getLogger(__name__)


class FollowupEmailGenerationPipeline(BasePipeline):
    
    def __init__(self, adapter: BaseAIAdapter):
        super().__init__(adapter)
    
    async def execute(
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
        **kwargs
    ) -> PipelineResult:
        start_time = time.time()
        
        try:
            prompt = FOLLOWUP_EMAIL_PROMPT.format(
                meeting_date=meeting_date or "Não especificado",
                participants=participants or "Não especificado",
                meeting_summary=meeting_summary or "Não especificado",
                key_points=key_points or "Não especificado",
                commitments=commitments or "Não especificado",
                next_steps=next_steps or "Não especificado",
                sender_name=sender_name or "Não especificado",
                sender_title=sender_title or "Não especificado",
                sender_company=sender_company or "Não especificado",
                recipient_name=recipient_name or "Não especificado",
                recipient_title=recipient_title or "Não especificado",
            )
            
            result = await self.adapter.complete_json(
                prompt=prompt,
                system_prompt=FOLLOWUP_EMAIL_SYSTEM,
                temperature=0.7,
                max_tokens=2000,
            )
            
            execution_time = int((time.time() - start_time) * 1000)
            pipeline_result = self._create_success_result(result, execution_time)
            self._log_execution(pipeline_result)
            return pipeline_result
            
        except Exception as e:
            execution_time = int((time.time() - start_time) * 1000)
            logger.error(f"FollowupEmailGenerationPipeline error: {e}")
            return self._create_error_result(str(e), execution_time)

from typing import Dict, Any
import time
import logging

from .base_pipeline import BasePipeline, PipelineResult
from ..adapters.base_adapter import BaseAIAdapter
from ..prompts.meeting_analysis import MEETING_ANALYSIS_PROMPT, MEETING_ANALYSIS_SYSTEM

logger = logging.getLogger(__name__)


class MeetingSummaryPipeline(BasePipeline):
    
    def __init__(self, adapter: BaseAIAdapter):
        super().__init__(adapter)
    
    async def execute(
        self,
        transcript: str,
        account_name: str = "",
        segment: str = "",
        status: str = "",
        main_objective: str = "",
        **kwargs
    ) -> PipelineResult:
        start_time = time.time()
        
        try:
            prompt = MEETING_ANALYSIS_PROMPT.format(
                account_name=account_name or "Não especificado",
                segment=segment or "Não especificado",
                status=status or "Não especificado",
                main_objective=main_objective or "Não especificado",
                transcript=transcript,
            )
            
            result = await self.adapter.complete_json(
                prompt=prompt,
                system_prompt=MEETING_ANALYSIS_SYSTEM,
                temperature=0.3,
                max_tokens=3000,
            )
            
            execution_time = int((time.time() - start_time) * 1000)
            pipeline_result = self._create_success_result(result, execution_time)
            self._log_execution(pipeline_result)
            return pipeline_result
            
        except Exception as e:
            execution_time = int((time.time() - start_time) * 1000)
            logger.error(f"MeetingSummaryPipeline error: {e}")
            return self._create_error_result(str(e), execution_time)

from typing import Dict, Any
import time
import logging

from .base_pipeline import BasePipeline, PipelineResult
from ..adapters.base_adapter import BaseAIAdapter
from ..prompts.pain_points import PAIN_POINTS_PROMPT, PAIN_POINTS_SYSTEM

logger = logging.getLogger(__name__)


class PainPointsExtractionPipeline(BasePipeline):
    
    def __init__(self, adapter: BaseAIAdapter):
        super().__init__(adapter)
    
    async def execute(
        self,
        content: str,
        segment: str = "",
        company_size: str = "",
        **kwargs
    ) -> PipelineResult:
        start_time = time.time()
        
        try:
            prompt = PAIN_POINTS_PROMPT.format(
                content=content,
                segment=segment or "Não especificado",
                company_size=company_size or "Não especificado",
            )
            
            result = await self.adapter.complete_json(
                prompt=prompt,
                system_prompt=PAIN_POINTS_SYSTEM,
                temperature=0.3,
                max_tokens=2000,
            )
            
            execution_time = int((time.time() - start_time) * 1000)
            pipeline_result = self._create_success_result(result, execution_time)
            self._log_execution(pipeline_result)
            return pipeline_result
            
        except Exception as e:
            execution_time = int((time.time() - start_time) * 1000)
            logger.error(f"PainPointsExtractionPipeline error: {e}")
            return self._create_error_result(str(e), execution_time)

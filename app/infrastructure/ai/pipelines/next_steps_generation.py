from typing import Dict, Any
import time
import logging

from .base_pipeline import BasePipeline, PipelineResult
from ..adapters.base_adapter import BaseAIAdapter
from ..prompts.next_steps import NEXT_STEPS_PROMPT, NEXT_STEPS_SYSTEM

logger = logging.getLogger(__name__)


class NextStepsGenerationPipeline(BasePipeline):
    
    def __init__(self, adapter: BaseAIAdapter):
        super().__init__(adapter)
    
    async def execute(
        self,
        account_name: str = "",
        current_phase: str = "",
        main_objective: str = "",
        relationship_health: str = "",
        last_interaction_summary: str = "",
        stakeholders_summary: str = "",
        risks_summary: str = "",
        opportunities_summary: str = "",
        **kwargs
    ) -> PipelineResult:
        start_time = time.time()
        
        try:
            prompt = NEXT_STEPS_PROMPT.format(
                account_name=account_name or "Não especificado",
                current_phase=current_phase or "Não especificado",
                main_objective=main_objective or "Não especificado",
                relationship_health=relationship_health or "Não especificado",
                last_interaction_summary=last_interaction_summary or "Sem informação",
                stakeholders_summary=stakeholders_summary or "Sem informação",
                risks_summary=risks_summary or "Sem informação",
                opportunities_summary=opportunities_summary or "Sem informação",
            )
            
            result = await self.adapter.complete_json(
                prompt=prompt,
                system_prompt=NEXT_STEPS_SYSTEM,
                temperature=0.5,
                max_tokens=2500,
            )
            
            execution_time = int((time.time() - start_time) * 1000)
            pipeline_result = self._create_success_result(result, execution_time)
            self._log_execution(pipeline_result)
            return pipeline_result
            
        except Exception as e:
            execution_time = int((time.time() - start_time) * 1000)
            logger.error(f"NextStepsGenerationPipeline error: {e}")
            return self._create_error_result(str(e), execution_time)

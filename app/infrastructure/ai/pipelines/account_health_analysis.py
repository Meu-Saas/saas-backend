from typing import Dict, Any
import time
import logging

from .base_pipeline import BasePipeline, PipelineResult
from ..adapters.base_adapter import BaseAIAdapter
from ..prompts.account_health import ACCOUNT_HEALTH_PROMPT, ACCOUNT_HEALTH_SYSTEM

logger = logging.getLogger(__name__)


class AccountHealthAnalysisPipeline(BasePipeline):
    
    def __init__(self, adapter: BaseAIAdapter):
        super().__init__(adapter)
    
    async def execute(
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
        **kwargs
    ) -> PipelineResult:
        start_time = time.time()
        
        try:
            prompt = ACCOUNT_HEALTH_PROMPT.format(
                account_name=account_name or "Não especificado",
                customer_tenure=customer_tenure or "Não especificado",
                current_revenue=current_revenue or "Não especificado",
                potential_revenue=potential_revenue or "Não especificado",
                wallet_share=wallet_share,
                last_interaction_date=last_interaction_date or "Não especificado",
                interaction_frequency=interaction_frequency,
                stakeholders_count=stakeholders_count,
                engaged_stakeholders_count=engaged_stakeholders_count,
                satisfaction_score=satisfaction_score or "Não especificado",
                open_tickets=open_tickets,
                avg_response_time=avg_response_time or "Não especificado",
                open_opportunities=open_opportunities,
                pipeline_value=pipeline_value or "Não especificado",
                identified_risks=identified_risks or "Nenhum identificado",
                recent_history=recent_history or "Sem histórico recente",
            )
            
            result = await self.adapter.complete_json(
                prompt=prompt,
                system_prompt=ACCOUNT_HEALTH_SYSTEM,
                temperature=0.3,
                max_tokens=3000,
            )
            
            execution_time = int((time.time() - start_time) * 1000)
            pipeline_result = self._create_success_result(result, execution_time)
            self._log_execution(pipeline_result)
            return pipeline_result
            
        except Exception as e:
            execution_time = int((time.time() - start_time) * 1000)
            logger.error(f"AccountHealthAnalysisPipeline error: {e}")
            return self._create_error_result(str(e), execution_time)

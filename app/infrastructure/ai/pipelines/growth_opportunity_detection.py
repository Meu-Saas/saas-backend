from typing import Dict, Any
import time
import logging

from .base_pipeline import BasePipeline, PipelineResult
from ..adapters.base_adapter import BaseAIAdapter
from ..prompts.growth_opportunity import GROWTH_OPPORTUNITY_PROMPT, GROWTH_OPPORTUNITY_SYSTEM

logger = logging.getLogger(__name__)


class GrowthOpportunityDetectionPipeline(BasePipeline):
    
    def __init__(self, adapter: BaseAIAdapter):
        super().__init__(adapter)
    
    async def execute(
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
        **kwargs
    ) -> PipelineResult:
        start_time = time.time()
        
        try:
            prompt = GROWTH_OPPORTUNITY_PROMPT.format(
                account_name=account_name or "Não especificado",
                segment=segment or "Não especificado",
                company_size=company_size or "Não especificado",
                current_revenue=current_revenue or "Não especificado",
                current_products=current_products or "Não especificado",
                current_wallet_share=current_wallet_share,
                potential_wallet_share=potential_wallet_share,
                wallet_share_gap=wallet_share_gap,
                stakeholders_info=stakeholders_info or "Sem informação",
                purchase_history=purchase_history or "Sem histórico",
                recent_interactions=recent_interactions or "Sem interações recentes",
                market_signals=market_signals or "Sem sinais de mercado",
            )
            
            result = await self.adapter.complete_json(
                prompt=prompt,
                system_prompt=GROWTH_OPPORTUNITY_SYSTEM,
                temperature=0.5,
                max_tokens=3000,
            )
            
            execution_time = int((time.time() - start_time) * 1000)
            pipeline_result = self._create_success_result(result, execution_time)
            self._log_execution(pipeline_result)
            return pipeline_result
            
        except Exception as e:
            execution_time = int((time.time() - start_time) * 1000)
            logger.error(f"GrowthOpportunityDetectionPipeline error: {e}")
            return self._create_error_result(str(e), execution_time)

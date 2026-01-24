from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from dataclasses import dataclass
from datetime import datetime
import logging

from ..adapters.base_adapter import BaseAIAdapter

logger = logging.getLogger(__name__)


@dataclass
class PipelineResult:
    success: bool
    data: Dict[str, Any]
    error: Optional[str] = None
    execution_time_ms: int = 0
    pipeline_name: str = ""
    timestamp: Optional[datetime] = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.utcnow()


class BasePipeline(ABC):
    
    def __init__(self, adapter: BaseAIAdapter):
        self.adapter = adapter
        self.name = self.__class__.__name__
    
    @abstractmethod
    async def execute(self, **kwargs) -> PipelineResult:
        pass
    
    def _create_success_result(self, data: Dict[str, Any], execution_time_ms: int) -> PipelineResult:
        return PipelineResult(
            success=True,
            data=data,
            execution_time_ms=execution_time_ms,
            pipeline_name=self.name,
        )
    
    def _create_error_result(self, error: str, execution_time_ms: int) -> PipelineResult:
        return PipelineResult(
            success=False,
            data={},
            error=error,
            execution_time_ms=execution_time_ms,
            pipeline_name=self.name,
        )
    
    def _log_execution(self, result: PipelineResult) -> None:
        if result.success:
            logger.info(f"Pipeline {self.name} executed successfully in {result.execution_time_ms}ms")
        else:
            logger.error(f"Pipeline {self.name} failed: {result.error}")

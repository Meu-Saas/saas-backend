from abc import ABC, abstractmethod
from typing import Optional, Dict, Any, List


class BaseAIAdapter(ABC):
    
    @abstractmethod
    async def complete(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2000,
        response_format: Optional[str] = None,
    ) -> str:
        pass
    
    @abstractmethod
    async def complete_json(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2000,
    ) -> Dict[str, Any]:
        pass
    
    @abstractmethod
    async def transcribe_audio(
        self,
        audio_file_path: str,
        language: str = "pt",
    ) -> Optional[str]:
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        pass

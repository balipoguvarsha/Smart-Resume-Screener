"""
Abstract base interface for LLM providers.
Decouples application logic from specific LLM vendors (OpenAI, Gemini, Local Mock, etc.).
"""
from abc import ABC, abstractmethod
from typing import Type, TypeVar, Optional
from pydantic import BaseModel

T = TypeVar("T", bound=BaseModel)


class BaseLLMProvider(ABC):
    """Abstract interface defining required LLM capabilities."""

    @abstractmethod
    def get_provider_name(self) -> str:
        """Returns the identifier name of the provider."""
        pass

    @abstractmethod
    def generate_text(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """Generate unstructured text from a prompt."""
        pass

    @abstractmethod
    def generate_structured(
        self,
        prompt: str,
        response_model: Type[T],
        system_prompt: Optional[str] = None,
    ) -> T:
        """
        Generate structured JSON output conforming to a Pydantic schema model.
        Handles JSON parsing, schema validation, and error recovery.
        """
        pass

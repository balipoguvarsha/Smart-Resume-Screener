"""
Factory to instantiate and manage LLM Provider instances.
Automatically handles fallbacks to MockLLMProvider if keys are missing.
"""
from typing import Optional
from backend.app.llm.base import BaseLLMProvider
from backend.app.llm.mock_provider import MockLLMProvider
from backend.app.core.config import get_settings
from backend.app.core.logging import logger


def get_llm_provider(force_provider: Optional[str] = None) -> BaseLLMProvider:
    """
    Returns an instance of BaseLLMProvider based on configuration.
    Falls back gracefully to MockLLMProvider if API keys are missing or invalid.
    """
    settings = get_settings()
    provider_type = (force_provider or settings.LLM_PROVIDER).lower().strip()

    if provider_type == "gemini":
        if settings.GEMINI_API_KEY:
            try:
                from backend.app.llm.gemini_provider import GeminiLLMProvider
                logger.info("Initializing Google Gemini LLM Provider.")
                return GeminiLLMProvider()
            except Exception as e:
                logger.warning(
                    f"Could not initialize Gemini provider: {e}. Falling back to MockLLMProvider."
                )
                return MockLLMProvider()
        else:
            logger.warning("GEMINI_API_KEY is not set in environment. Falling back to MockLLMProvider.")
            return MockLLMProvider()

    elif provider_type == "openai":
        if settings.OPENAI_API_KEY:
            try:
                from backend.app.llm.openai_provider import OpenAILLMProvider
                logger.info("Initializing OpenAI LLM Provider.")
                return OpenAILLMProvider()
            except Exception as e:
                logger.warning(
                    f"Could not initialize OpenAI provider: {e}. Falling back to MockLLMProvider."
                )
                return MockLLMProvider()
        else:
            logger.warning("OPENAI_API_KEY is not set in environment. Falling back to MockLLMProvider.")
            return MockLLMProvider()

    elif provider_type == "mock":
        logger.info("Using MockLLMProvider (Local deterministic offline provider).")
        return MockLLMProvider()

    else:
        logger.warning(f"Unknown LLM provider '{provider_type}'. Defaulting to MockLLMProvider.")
        return MockLLMProvider()

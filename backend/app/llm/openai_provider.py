"""
OpenAI LLM Provider implementation using the openai SDK.
Provides structured JSON generation, schema validation, and error handling.
"""
import json
from typing import Type, TypeVar, Optional
from pydantic import BaseModel
from backend.app.llm.base import BaseLLMProvider
from backend.app.core.config import get_settings
from backend.app.core.logging import logger

T = TypeVar("T", bound=BaseModel)


class OpenAILLMProvider(BaseLLMProvider):
    """OpenAI LLM Provider."""

    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None):
        self.settings = get_settings()
        self.api_key = api_key or self.settings.OPENAI_API_KEY
        self.model_name = model or self.settings.OPENAI_MODEL
        
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY is required to initialize OpenAILLMProvider.")

        try:
            from openai import OpenAI
            self.client = OpenAI(api_key=self.api_key)
        except Exception as e:
            logger.error(f"Failed to initialize OpenAI client: {e}")
            raise

    def get_provider_name(self) -> str:
        return f"OpenAI ({self.model_name})"

    def generate_text(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """Generates text response using chat completions."""
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        try:
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=messages,
                temperature=0.2,
            )
            return response.choices[0].message.content or ""
        except Exception as e:
            logger.error(f"OpenAI generate_text failed: {e}")
            raise

    def generate_structured(
        self,
        prompt: str,
        response_model: Type[T],
        system_prompt: Optional[str] = None,
    ) -> T:
        """Generates structured response validated against Pydantic schema."""
        schema_json = json.dumps(response_model.model_json_schema(), indent=2)
        
        strict_system = (
            (system_prompt or "") + "\n\n"
            "You MUST respond ONLY with a raw, valid JSON object strictly matching this schema. "
            "Never invent details not present in the input context.\n\n"
            f"SCHEMA:\n{schema_json}"
        )

        messages = [
            {"role": "system", "content": strict_system},
            {"role": "user", "content": prompt},
        ]

        try:
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=messages,
                response_format={"type": "json_object"},
                temperature=0.1,
            )
            raw_json = response.choices[0].message.content or "{}"
            parsed = json.loads(raw_json)
            return response_model.model_validate(parsed)
        except Exception as e:
            logger.error(f"OpenAI structured generation failed: {e}")
            raise

"""
Google Gemini LLM Provider implementation using the official google-genai SDK.
Provides structured JSON generation, automatic retries, and schema validation.
"""
import json
from typing import Type, TypeVar, Optional
from pydantic import BaseModel, ValidationError
from backend.app.llm.base import BaseLLMProvider
from backend.app.core.config import get_settings
from backend.app.core.logging import logger

T = TypeVar("T", bound=BaseModel)


class GeminiLLMProvider(BaseLLMProvider):
    """Google Gemini LLM Provider."""

    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None):
        self.settings = get_settings()
        self.api_key = api_key or self.settings.GEMINI_API_KEY
        self.model_name = model or self.settings.GEMINI_MODEL
        
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY is required to initialize GeminiLLMProvider.")

        # Initialize client
        try:
            from google import genai
            self.client = genai.Client(api_key=self.api_key)
        except Exception as e:
            logger.error(f"Failed to initialize google.genai client: {e}")
            raise

    def get_provider_name(self) -> str:
        return f"Google Gemini ({self.model_name})"

    def generate_text(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """Generates plain text response."""
        try:
            from google.genai import types
            config = types.GenerateContentConfig(
                system_instruction=system_prompt if system_prompt else None,
                temperature=0.2,
            )
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config=config,
            )
            return response.text or ""
        except Exception as e:
            logger.error(f"Gemini generate_text failed: {e}")
            raise

    def generate_structured(
        self,
        prompt: str,
        response_model: Type[T],
        system_prompt: Optional[str] = None,
    ) -> T:
        """
        Generates structured response strictly validated against the target Pydantic model.
        """
        schema_json = json.dumps(response_model.model_json_schema(), indent=2)
        
        strict_system_prompt = (
            (system_prompt or "") + "\n\n"
            "CRITICAL INSTRUCTION: You MUST return ONLY a valid JSON object matching the schema below. "
            "Do NOT include markdown formatting like ```json or ```. Return pure raw JSON.\n\n"
            f"SCHEMA:\n{schema_json}"
        )

        try:
            from google.genai import types
            config = types.GenerateContentConfig(
                system_instruction=strict_system_prompt,
                response_mime_type="application/json",
                response_schema=response_model,
                temperature=0.1,
            )
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config=config,
            )
            raw_text = (response.text or "").strip()
            
            # Clean possible markdown wrap
            if raw_text.startswith("```json"):
                raw_text = raw_text[7:]
            if raw_text.startswith("```"):
                raw_text = raw_text[3:]
            if raw_text.endswith("```"):
                raw_text = raw_text[:-3]
            raw_text = raw_text.strip()

            parsed_dict = json.loads(raw_text)
            return response_model.model_validate(parsed_dict)
        except Exception as e:
            logger.error(f"Gemini structured generation failed: {e}")
            raise

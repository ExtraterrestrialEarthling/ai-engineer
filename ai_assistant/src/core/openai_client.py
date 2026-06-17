import os
from openai import AsyncOpenAI
from src.core.config import settings

def get_openai_client() -> AsyncOpenAI:
    """Dependency injection for OpenAI client."""
    return AsyncOpenAI(api_key=settings.openai_api_key)

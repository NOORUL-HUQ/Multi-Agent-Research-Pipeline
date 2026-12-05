import os
from typing import Optional
from langchain_core.language_models.chat_models import BaseChatModel

def get_llm(
    provider: Optional[str] = None,
    model: Optional[str] = None,
    temperature: float = 0.0
) -> BaseChatModel:
    """
    Instantiates an LLM provider based on environment variables or explicit parameters.
    Supports Google Gemini, OpenAI, Anthropic, or Ollama.
    """
    # Auto-detect provider if not explicitly provided
    if not provider:
        if os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY"):
            provider = "google"
        elif os.getenv("OPENAI_API_KEY"):
            provider = "openai"
        elif os.getenv("ANTHROPIC_API_KEY"):
            provider = "anthropic"
        else:
            provider = os.getenv("LLM_PROVIDER", "google").lower()
    else:
        provider = provider.lower()

    if provider in ("google", "gemini"):
        from langchain_google_genai import ChatGoogleGenerativeAI
        api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
        model_name = model or os.getenv("LLM_MODEL", "gemini-3.6-flash")
        return ChatGoogleGenerativeAI(
            model=model_name,
            temperature=temperature,
            google_api_key=api_key
        )

    elif provider == "anthropic":
        from langchain_anthropic import ChatAnthropic
        model_name = model or os.getenv("LLM_MODEL", "claude-3-5-sonnet-20241022")
        return ChatAnthropic(model=model_name, temperature=temperature)

    elif provider == "ollama":
        try:
            from langchain_ollama import ChatOllama
        except ImportError:
            from langchain_community.chat_models import ChatOllama
        model_name = model or os.getenv("LLM_MODEL", "llama3.1")
        return ChatOllama(model=model_name, temperature=temperature)

    else:
        from langchain_openai import ChatOpenAI
        model_name = model or os.getenv("LLM_MODEL", "gpt-4o")
        return ChatOpenAI(model=model_name, temperature=temperature)

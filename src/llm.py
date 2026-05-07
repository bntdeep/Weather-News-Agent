from functools import lru_cache

from langchain_openai import AzureChatOpenAI

from src.config import settings


@lru_cache(maxsize=1)
def get_llm() -> AzureChatOpenAI:
    return AzureChatOpenAI(
        azure_endpoint=settings.azure_openai_endpoint,
        api_key=settings.azure_openai_api_key,
        azure_deployment=settings.azure_openai_deployment,
        api_version=settings.azure_openai_api_version,
        temperature=0.3,
    )


@lru_cache(maxsize=1)
def get_eval_llm() -> AzureChatOpenAI:
    """Deterministic LLM instance for evaluation scoring."""
    return AzureChatOpenAI(
        azure_endpoint=settings.azure_openai_endpoint,
        api_key=settings.azure_openai_api_key,
        azure_deployment=settings.azure_openai_deployment,
        api_version=settings.azure_openai_api_version,
        temperature=0,
    )


llm = get_llm()

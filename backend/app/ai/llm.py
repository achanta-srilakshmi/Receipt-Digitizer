from langchain_openai import ChatOpenAI

from app.core.config import settings


_vision_llm = None


def get_vision_llm():
    global _vision_llm
    if _vision_llm is None:
        _vision_llm = ChatOpenAI(
            model=settings.LLM_MODEL,
            base_url=settings.LITELLM_PROXY_URL,
            api_key=settings.LITELLM_API_KEY,
            timeout=30,
            max_retries=2,
        )
    return _vision_llm
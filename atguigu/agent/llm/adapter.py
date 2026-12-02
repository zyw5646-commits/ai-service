from typing import Any

from langchain_deepseek import ChatDeepSeek
from langchain_openai import ChatOpenAI

from atguigu.common import settings
from atguigu.common.settings import get_settings, Settings


def get_model_client():
    """根据参数切换不同模型的智能体"""

    settings = get_settings()

    # 参数配置
    model_kwargs: dict[str, Any] = {
        "model": settings.llm_model,
        "api_key": settings.llm_api_key,
        "base_url": settings.llm_base_url,
        "temperature": 0,
        "timeout": settings.llm_timeout_seconds
    }

    # 返回一个deepseek的agent
    if settings.llm_provider == "deepseek":
        return ChatDeepSeek(
            **model_kwargs,
            extra_body={
                "thinking": {
                    "type": settings.llm_thinking_mode
                }
            }
        )

    # 返回一个qwen的agent
    if settings.llm_provider == "qwen":
        return ChatOpenAI(
            **model_kwargs,
            # use_responses_api=False,
            extra_body={
                "enable_thinking": settings.llm_thinking_mode == "enable"
            }
        )

    return ChatOpenAI(**model_kwargs)

if __name__ == "__main__":
    # settings.llm_provider = "deepseek"
    llm = get_model_client()
    response = llm.invoke("你好,介绍一下你自己，然后初次见面，给我作一首七言绝句")
    print(response.content)
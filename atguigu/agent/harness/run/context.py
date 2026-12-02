import json
from dataclasses import dataclass
from typing import Any, NotRequired

from langchain.agents import AgentState
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from atguigu.app.schemas import AgentRunRequest
from atguigu.common.settings import get_settings


# 运行时(invoke)上下文 frozen冻结属性，slots
@dataclass(frozen=True, slots=True)
class AgentRuntimeContext():
    access_token: str
    trace_id: str

# 运行时全局数据状态
class AgentRuntimeState(AgentState):
    active_skill_code: NotRequired[str]


# 拆解构建当前消息
def _build_current_messages(messages: list[dict[str, Any]]) -> str:
    # 将轮次多条message合并成一条（_format_message）
    messages_contents = [_format_message(message) for message in messages]

    if len(messages_contents) == 1:
        return messages_contents[0]

    # 拼接（join）
    items = "\n".join(
        f"{i}.{content}" for i, content in enumerate(messages_contents, start=1))  # 带换行的字符串，方便ai理解

    return "当前用户发送了多条消息，请作为一个整体来理解，最新的轮次消息是:\n" + items


# 消息数据格式化(Message(Base))
def _format_message(message):
    # 普通text文本结构直接取值
    if message["type"] == "text":
        return str(message["content"].get("text"))
    # 对象架构转换并加以说明
    message_content = message["content"]
    return "该消息是一个对象结构:\n" + json.dumps(message_content, ensure_ascii=False)


def _is_user_message(message: dict[str, Any]) -> bool:
    return str(message.get("role", "")).lower() == "user"


# 拆解构建历史消息
def _build_history_messages(history):
    settings = get_settings()
    candidate_history_messages = history[-settings.history_message_limit:]
    usages_total = 0
    messages = []  # 经过拆解的消息
    for message in reversed(candidate_history_messages):
        message_content_len = len(_format_message(message))  # 格式化之后的消息的长度
        if message_content_len + usages_total > settings.history_character_budget:
            break
        messages.append(message)
        usages_total += message_content_len
    messages.reverse()
    user_role_message_index = next(
        (index for index, message in enumerate(messages) if _is_user_message(message)),
        None,
    )

    return messages if user_role_message_index is None else messages[user_role_message_index:]


# 上下文工具
def build_messages(payload: AgentRunRequest) -> list[BaseMessage]:
    messages = payload.messages  # 未经处理的messages

    # 封装当前上下文和历史上下文消息
    history_messages: list[dict[str, Any]] = _build_history_messages(payload.history)  # 拆解历史消息

    messages = [
        (HumanMessage if _is_user_message(message) else AIMessage)(content=_format_message(message))
        # 最好对message格式化一下
        for message in history_messages
    ]

    current_messages = _build_current_messages(payload.messages)  # 拆解当前消息
    messages.append(HumanMessage(content=current_messages))
    return messages  # 返回结果

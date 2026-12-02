import logging
import time
from collections.abc import Awaitable, Callable
from typing import Any

from pydantic import BaseModel

from atguigu.app.models.enums import ToolResultCode
from atguigu.app.models.models import AgentToolCall
from atguigu.infrastructure.db import async_session_factory


logger = logging.getLogger(__name__)


class ToolResult(BaseModel):
    success: bool
    code: str
    message: str
    data: Any | None = None


# 执行器
class ToolExecutor:
    async def execute_tool(
        self,
        trace_id: str,
        tool_call_id: str,
        tool_name: str,
        tool_arguments: dict[str, Any],
        operation: Callable[[], Awaitable[Any]],
    ) -> str:
        start_time = time.perf_counter()
        try:
            result = ToolResult.model_validate(await operation())
        except Exception:
            logger.exception("业务工具查询失败 [%s]", tool_name)
            result = ToolResult(
                success=False,
                code=ToolResultCode.TOOL_CALL_FAILED,
                message="暂时无法获取可靠的业务数据",
            )

        latency_ms = int((time.perf_counter() - start_time) * 1000)
        tool_call = AgentToolCall(
            trace_id=trace_id,
            tool_call_id=tool_call_id,
            tool_name=tool_name,
            arguments=tool_arguments,
            result=result.model_dump(mode="json"),
            success=result.success,
            latency_ms=latency_ms,
        )
        async with async_session_factory() as session:
            session.add(tool_call)
            await session.commit()

        return result.model_dump_json()

# 执行器实例
tool_executor = ToolExecutor()

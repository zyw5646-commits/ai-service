from typing import Annotated, Any

from fastapi import APIRouter, Depends

from atguigu.app.dependencies import UserDep, require_internal_service, AgentExecutorDep
from atguigu.app.schemas import AgentRunRequest

router = APIRouter(tags=["aiservice服务接口"])


@router.post("/internal/v1/agent/runs")
async def start_run_endpoint(
        payload: AgentRunRequest,
        current_user: UserDep,  # 鉴权用户
        _: Annotated[None, Depends(require_internal_service)],  # 鉴权服务器
        agent_executor: AgentExecutorDep
) -> dict[str, Any]:
    run_result = await agent_executor.start_run(payload, current_user.access_token)
    return run_result

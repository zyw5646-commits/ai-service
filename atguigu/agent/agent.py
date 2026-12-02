from langchain.agents import create_agent

from atguigu.agent.harness.middleware.scope import SkillScopeMiddleware
from atguigu.agent.harness.run.context import AgentRuntimeState, AgentRuntimeContext
from atguigu.agent.harness.tools.catalog import TOOL_CATALOG
from atguigu.agent.llm.adapter import get_model_client
from atguigu.agent.llm.output import AgentOutput
from atguigu.agent.llm.prompt import BASE_PROMPT, build_system_prompt

# 服务的智能体
def build_agent():
    return create_agent(
        model=get_model_client(),
        tools=TOOL_CATALOG.get_agent_tools(),  # TOOL_CATALOG.get_agent_tools(),
        middleware=[SkillScopeMiddleware()],
        response_format=AgentOutput,
        state_schema=AgentRuntimeState,  # 全局数据状态
        context_schema=AgentRuntimeContext,  # 运行时参数
        system_prompt=build_system_prompt(),
        name="智能服务agent"
    )

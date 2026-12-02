from typing import Awaitable, Callable

from langchain.agents.middleware import AgentMiddleware, ModelRequest, ModelResponse

from atguigu.agent.harness.rules.skill import SKILL_CATALOG
from atguigu.agent.harness.run.context import AgentRuntimeContext, AgentRuntimeState
from atguigu.agent.llm.output import AgentOutput



class SkillScopeMiddleware(AgentMiddleware[AgentRuntimeState, AgentRuntimeContext,  AgentOutput]):
    async def awrap_model_call(
        self,
        request: ModelRequest[AgentRuntimeContext],
        handler: Callable[[ModelRequest[AgentRuntimeContext]], Awaitable[ModelResponse[AgentOutput]]],
    ) -> ModelResponse[AgentOutput]:
        print("执行中间件，给模型load_skill工具，让他根据用户问题加载对应的技能...")  # 领域控制
        allow_tool_name = ["load_skill"]  # 加载技能的工具

        # 通过load_skill的调用获取当前行为llm所选择的active_skill_code
        skill_code = request.state.get("active_skill_code")
        print("当前行为llm所选择的active_skill_code为：", skill_code)
        if skill_code is not None:
            skill_definition = SKILL_CATALOG.get_definition(skill_code)
            allow_tool_name.extend(skill_definition.tools)
            print(f"执行中间件，根据{skill_code}加载对应的工具集")
        tools = [tool for tool in request.tools if tool.name in allow_tool_name]  # 已经通过领域加载的工具集
        print(f"执行中间件，已经通过领域加载的工具集:{tools}")
        return await handler(request.override(tools=tools))  # 替换领域工具集



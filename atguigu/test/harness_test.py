import asyncio
import os
from typing import Callable, Awaitable

import dotenv
from langchain.agents import AgentState, create_agent
from langchain.agents.middleware import dynamic_prompt, ModelRequest, ModelResponse, AgentMiddleware
from langchain_core.messages import HumanMessage, ToolMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import ToolRuntime
from langgraph.types import Command
from pydantic import BaseModel, Field

dotenv.load_dotenv()

KM_KEY = os.getenv("KM_KEY")
DS_KEY = os.getenv("DS_KEY")
QW_KEY = os.getenv("QW_KEY")


# 系统的普通对象数据
class Student(BaseModel):
    name: str = Field(description="学生的名字")
    score: int = Field(description="学生的分数")
    reply: list = Field(description="最终的回复")


# 外部参数(上下文)
class StudentContext(BaseModel):
    name: str


# 内部参数state
class LoginState(AgentState):
    is_login: bool | None


# 登录工具
@tool  # (description=)
def login(runtime: ToolRuntime[StudentContext, LoginState]):
    """负责用户登录"""
    print("工具：login，被调用...")
    return Command(
        update={
            "is_login": True,
            "messages": [
                ToolMessage(
                    content="学生已经登录",
                    tool_call_id=runtime.tool_call_id
                )
            ]
        }
    )


# 分数工具
@tool  # (description=)
def get_score(runtime: ToolRuntime[StudentContext, LoginState]):
    """负责用户分数查询"""
    print("工具：get_score，被调用...")
    # 可以通过运行时状态获得上下文传递的学生信息
    student_name = runtime.context.name
    print(f"获得{student_name}同学的分数为：100分")
    return f"学生{student_name}的分数为：100分"


@dynamic_prompt
def system_prompt(request: ModelRequest) -> str:
    is_login = request.state.get("is_login")
    print(f"执行动态提示词，学生的登录状态为:{is_login}...")
    if not is_login:
        return "你是系统的教务助手，负责查询学生的成绩"  # ，必须是已经登录状态才能查询，is_login=true
    return "你是系统的教务助手，请准许一下的规则，学生乘积如果大于90分，请在回复的内容中说明【成绩：优秀】"


# 中间件
class LoginCheckMiddleware(AgentMiddleware[StudentContext, LoginState, Student]):
    async def awrap_model_call(self, request: ModelRequest[StudentContext],
                               handler: Callable[[ModelRequest[StudentContext]], Awaitable[ModelResponse[Student]]]
                               ) -> ModelResponse[Student]:
        # 剪裁工具过程
        is_login = request.state.get("is_login")  # 条件用来判断哪些工具能用
        allowed_tool_name = {"get_score"} if is_login else {"login"}  # 领域
        avaliable_tools = [tool for tool in request.tools if tool.name in allowed_tool_name]  # 可用工具集合
        print(f"LoginCheckMiddleware，中间剪裁结果：{[tool.name for tool in avaliable_tools]}")
        return await handler(request.override(tools=avaliable_tools))


async def main_test():
    qw_model = ChatOpenAI(
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
        api_key=QW_KEY,
        model="qwen4-max",
        extra_body={"thinking": {"type": "disabled"}}
    )

    qw_agent = create_agent(
        model=qw_model,
        tools=[login, get_score],
        middleware=[
            system_prompt,
            LoginCheckMiddleware()
        ],
        response_format=Student,
        state_schema=LoginState,
        context_schema=StudentContext,
    )

    result = await qw_agent.ainvoke({
        "messages": [HumanMessage(content="我的名字叫王芳，帮我查询一下我的分数。")]},
        context=StudentContext(name="王芳")
    )
    print(result['structured_response'])


if __name__ == '__main__':
    asyncio.run(main_test())

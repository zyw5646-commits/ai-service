import asyncio
import os

import dotenv
from langchain.agents import create_agent
from langchain_core.messages import HumanMessage
from langchain_deepseek import ChatDeepSeek
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field

dotenv.load_dotenv()

KM_KEY = os.getenv("KM_KEY")
DS_KEY = os.getenv("DS_KEY")
QW_KEY = os.getenv("QW_KEY")

# 输出json固定结构数据
class User(BaseModel):
    name: str = Field(description="用户的名字")
    age: int = Field(description="用户的年龄")
    skills: list = Field(description="用户的技能")

# ds_agent
async def agent_ds():
    ds_model = ChatDeepSeek(
        base_url="https://api.deepseek.com",
        api_key=DS_KEY,
        model="deepseek-flash",
        extra_body={"thinking": {"type": "disabled"}}
    )

    agent = create_agent(
        model=ds_model,
        tools=[],
        # response_format=User
    )

    result = await agent.ainvoke({"messages":[
        HumanMessage(content="你好，我交王芳，我今年18岁，我喜欢画画")
    ]})

    print(result)


# qw_agent
async def agent_qw():
    qw_model = ChatOpenAI(
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
        api_key=QW_KEY,
        model="qwen4-max",
        extra_body={"thinking": {"type": "disabled"}}
    )

    agent = create_agent(
        model=qw_model,
        tools=[],
        # response_format=User
    )

    result = await agent.ainvoke({"messages":[
        HumanMessage(content="你好，我交王芳，我今年18岁，我喜欢画画")
    ]})

    print(result)

if __name__ == '__main__':
    asyncio.run(agent_ds())
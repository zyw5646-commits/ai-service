import asyncio
import os

import dotenv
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

# kimi
async def structured_km():
    # openai
    km_model = ChatOpenAI(
        base_url="https://api.moonshot.cn/v1",
        api_key=KM_KEY,
        model="kimi-k3",
        # provider="" # 接口协议
    )
    runnable_object = km_model.with_structured_output(User)
    result = await runnable_object.ainvoke("我叫王芳，我今年18岁，我喜欢编程")
    print(result)

# deepseek
async def structured_ds():
    # openai
    ds_model = ChatOpenAI(
        base_url="https://api.deepseek.com",
        api_key=DS_KEY,
        model="deepseek-flash",
        extra_body={"thinking":{"type":"disabled"}} # 不让模型反馈和打印推理过程
    )

    runnable_object = ds_model.with_structured_output(User, method="function_calling")
    result = await runnable_object.ainvoke("我叫王芳，我今年18岁，我喜欢编程")
    print(result)

# qwen
async def structured_qw():
    # openai
    qw_model = ChatOpenAI(
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
        api_key=QW_KEY,
        model="qwen3.8-max",
        extra_body={"thinking":{"type":"disabled"}} # 不让模型反馈和打印推理过程
    )

    runnable_object = qw_model.with_structured_output(User, method="function_calling")
    result = await runnable_object.ainvoke("你好")
    print(result)


if __name__ == "__main__":
    asyncio.run(structured_qw())

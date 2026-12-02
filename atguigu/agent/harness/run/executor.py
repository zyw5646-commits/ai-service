# harness调用入口
import time
from typing import Any

from fastapi import HTTPException
from langchain_core.callbacks import UsageMetadataCallbackHandler
from langchain_core.messages import BaseMessage

from atguigu.agent.harness.run.context import AgentRuntimeContext, build_messages
from atguigu.agent.harness.validator.validator import Validator
from atguigu.app.models.enums import AgentTraceStatus
from atguigu.app.models.models import AgentTrace
from atguigu.common.settings import get_settings


class AgentExecutor():
    def __init__(self, session, agent):
        self._session = session
        self._agent = agent
        self._settings = get_settings()
        self._validator = Validator()

    async def start_run(self, payload, access_token):
        """执行agent，返回给客服系统回复"""

        # 1 生成智能体运行日志
        agent_trace = AgentTrace(
            conversation_id=payload.conversation_id,
            status=AgentTraceStatus.RUNNING,
            model_name=self._settings.llm_model,
            prompt_version=self._settings.prompt_version
        )
        self._session.add(agent_trace)
        await self._session.commit()

        # 2 给运行时加入参数invoke(参数)
        runtime_context = AgentRuntimeContext(
            access_token=access_token,
            trace_id=agent_trace.id
        )
        start_time = time.perf_counter()  # 记录当前时间
        # 3 执行agent
        try:
            run_result, input_tokens, output_tokens = await self._execute_agent(runtime_context,
                                                                                payload)  # todo 智能体运行结果
            print(run_result)
            print(input_tokens)
            print(output_tokens)
        except Exception as e:
           # 将 异常信息更新到智能体运行日志
            print("智能体运行异常...")
            agent_trace.status = AgentTraceStatus.FAILED
            agent_trace.result = {"text": "Agent运行时异常"}
            latency_ms = time.perf_counter() - start_time  # 记录当前时间
            agent_trace.latency_ms = int(latency_ms*1000)
            await self._session.commit()
            raise HTTPException(status_code=500, detail=f"ai服务运行异常，异常信息如下：{e}")

        # 4 更新智能体运行日志
        agent_trace.status = AgentTraceStatus.COMPLETED
        agent_trace.result = run_result
        latency_ms = time.perf_counter() - start_time  # 记录当前时间
        agent_trace.latency_ms = int(latency_ms*1000)
        agent_trace.input_tokens = input_tokens
        agent_trace.output_tokens = output_tokens
        await self._session.commit()
        return run_result

    # 调用智能体
    async def _execute_agent(self, runtime_context, payload):

        # 1 上下文准备
        messages: list[BaseMessage] = build_messages(payload)  # 筹备上下文

        # 2 调用agent
        call_back = UsageMetadataCallbackHandler()  # 收集智能体运行元数据
        state: dict[str, Any] = await self._agent.ainvoke( # 调用智能体
            {"messages": messages}, # [(HumanMessage(content=...),(AIMessage(content=...))]
            context=runtime_context,
            config={"callbacks": [call_back]}  # 收集元数据
        )

        # 3 结果处理
        validated_result: dict[str, Any] = {}
        validated_result = await self._validator.validate(state['structured_response'])  # 结果评估
        input_tokens, output_tokens = self._summarize_tokens(call_back)  # 摘要

        # 4 返回结果
        return validated_result, input_tokens, output_tokens

    # 摘要
    def _summarize_tokens(self, call_back):
        all_model_metadata: list[dict[str, Any]] = list(call_back.usage_metadata.values())
        input_tokens = sum((model_metadata.get('input_tokens') or 0) for model_metadata in all_model_metadata)
        output_tokens = sum((model_metadata.get('output_tokens') or 0) for model_metadata in all_model_metadata)
        return input_tokens, output_tokens

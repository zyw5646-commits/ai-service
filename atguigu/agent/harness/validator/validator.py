from typing import Any

from atguigu.agent.harness.rules.action import ACTION_CATALOG


class ValidateOutputError(ValueError):
    pass


class Validator:
    # 校验智能体返结果，防止幻觉
    async def validate(self, output: Any):
        print("智能体运行结果评估...")
        result = output.model_dump()
        page_action = result.get("page_action")
        if page_action:
            action_code = page_action.get("action_code") # 获取页面编码
            resource_id = page_action.get("resource_id")  # 获取资源id(product_id,order_id)
            definition = ACTION_CATALOG.get_definition(action_code)
            result["page_action"] = definition.build(resource_id)
        return  result # 将python对象转换为一个dict字段对象

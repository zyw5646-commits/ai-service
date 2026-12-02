from enum import StrEnum

from langchain_core.tools import BaseTool

from atguigu.agent.harness.tools.definitions import (
    get_logistics,
    get_order,
    get_product,
    list_after_sales,
    list_orders,
    load_skill,
    search_products,
)


class ToolCategory(StrEnum):
    BUSINESS = "BUSINESS"
    GUIDANCE = "GUIDANCE"
    KNOWLEDGE = "KNOWLEDGE"

#工具目录
class ToolCatalog:
    def __init__(self, tool_catalogs: list[tuple[BaseTool, ToolCategory]]):
        self.tools = [tool for tool, _ in tool_catalogs]
        self.categories = {tool.name: category for tool, category in tool_catalogs}

    def get_agent_tools(self):
        return self.tools

    def get_category(self, tool_name: str) -> ToolCategory:
        return self.categories[tool_name]


# python实例
TOOL_CATALOG = ToolCatalog(
    [
        (search_products, ToolCategory.BUSINESS),
        (get_product, ToolCategory.BUSINESS),
        (list_orders, ToolCategory.BUSINESS),
        (get_order, ToolCategory.BUSINESS),
        (get_logistics, ToolCategory.BUSINESS),
        (list_after_sales, ToolCategory.BUSINESS),
        (load_skill, ToolCategory.GUIDANCE),
    ]
)

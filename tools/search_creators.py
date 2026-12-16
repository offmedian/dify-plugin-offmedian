from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.utils import build_query_params, run_json_tool


class SearchCreatorsTool(Tool):
    """Search and rank tracked public X creators on OffMedian."""

    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        params = build_query_params(
            tool_parameters,
            {
                "domain": "domain",
                "sort": "sort",
                "lang": "lang",
                "tier": "tier",
                "tag": "tag",
                "q": "q",
                "limit": "limit",
            },
        )
        yield from run_json_tool(self, "GET", "/creators", params=params)

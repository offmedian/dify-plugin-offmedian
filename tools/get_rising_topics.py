from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.utils import build_query_params, run_json_tool


class GetRisingTopicsTool(Tool):
    """Fetch rising topic clusters, mindshare, and signal lag from OffMedian."""

    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        params = build_query_params(
            tool_parameters,
            {
                "window": "window",
                "domain": "domain",
                "sub_domain": "subDomain",
            },
        )
        yield from run_json_tool(self, "GET", "/topics", params=params)

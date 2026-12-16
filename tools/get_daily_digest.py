from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.utils import OffMedianAPIError, normalize_date, run_json_tool


class GetDailyDigestTool(Tool):
    """Fetch OffMedian's compiled daily bilingual signal digest issue."""

    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        try:
            date_str = normalize_date(tool_parameters.get("date"))
        except OffMedianAPIError as exc:
            yield self.create_text_message(str(exc))
            return
        params = {"date": date_str} if date_str else None
        yield from run_json_tool(self, "GET", "/daily", params=params)

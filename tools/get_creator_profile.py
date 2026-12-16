from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.utils import OffMedianAPIError, creator_path, run_json_tool


class GetCreatorProfileTool(Tool):
    """Fetch a tracked X creator's profile, portfolio, AI dossier, and top hits."""

    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        try:
            path = creator_path(str(tool_parameters.get("handle") or ""))
        except OffMedianAPIError as exc:
            yield self.create_text_message(str(exc))
            return
        yield from run_json_tool(self, "GET", path)

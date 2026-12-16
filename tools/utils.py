from collections.abc import Generator
import re
from typing import Any
from urllib.parse import quote

import requests
from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

API_BASE_URL = "https://offmedian.com/api/v1"
REQUEST_TIMEOUT = 30
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
HANDLE_RE = re.compile(r"^[A-Za-z0-9_]{1,30}$")


class OffMedianAPIError(Exception):
    """Raised when the OffMedian API returns an error or cannot be reached."""


def _headers(api_key: str) -> dict[str, str]:
    return {
        "Authorization": f"Bearer {api_key.strip()}",
        "Accept": "application/json",
        "User-Agent": "dify-plugin-offmedian/0.1.0",
    }


def _request_json(
    method: str,
    api_key: str,
    path: str,
    *,
    params: dict[str, str] | None = None,
    timeout: int = REQUEST_TIMEOUT,
) -> dict[str, Any]:
    if not api_key or not api_key.strip():
        raise OffMedianAPIError("OffMedian API key is missing.")
    url = f"{API_BASE_URL}{path}"
    try:
        response = requests.request(
            method,
            url,
            params=params,
            headers=_headers(api_key),
            timeout=timeout,
        )
    except requests.RequestException as exc:
        raise OffMedianAPIError(f"Request to OffMedian failed: {exc}") from exc

    try:
        payload: Any = response.json()
    except ValueError:
        payload = {"message": response.text[:300]}

    if not isinstance(payload, dict):
        payload = {"data": payload}

    if response.status_code >= 400:
        err = payload.get("error") if isinstance(payload.get("error"), dict) else {}
        msg = (
            err.get("message")
            or payload.get("detail")
            or payload.get("message")
            or f"HTTP {response.status_code}"
        )
        code = err.get("code")
        prefix = f"{code}: " if isinstance(code, str) and code else ""
        raise OffMedianAPIError(f"OffMedian API error ({response.status_code}): {prefix}{msg}")

    return payload


def validate_api_key(api_key: str) -> dict[str, Any]:
    """Validate an OffMedian Bearer key against GET /api/v1/daily."""
    return _request_json("GET", api_key, "/daily", timeout=15)


def normalize_handle(raw: Any) -> str:
    """Normalize an X handle by stripping leading @ and validating format."""
    cleaned = str(raw or "").strip().lstrip("@")
    if not cleaned or not HANDLE_RE.match(cleaned):
        raise OffMedianAPIError("Handle must be 1-30 letters, numbers, or underscores.")
    return cleaned


def normalize_date(raw: Any) -> str | None:
    """Validate optional YYYY-MM-DD date string."""
    cleaned = str(raw or "").strip()
    if not cleaned:
        return None
    if not DATE_RE.match(cleaned):
        raise OffMedianAPIError("Date must use YYYY-MM-DD format.")
    return cleaned


def build_query_params(
    tool_parameters: dict[str, Any],
    mapping: dict[str, str],
) -> dict[str, str]:
    """Map non-empty tool parameters onto OffMedian API query keys."""
    params: dict[str, str] = {}
    for param_key, query_key in mapping.items():
        val = tool_parameters.get(param_key)
        if val is None:
            continue
        if isinstance(val, bool):
            if val:
                params[query_key] = "true"
            continue
        cleaned = str(val).strip()
        if cleaned:
            params[query_key] = cleaned
    return params


def run_json_tool(
    tool: Tool,
    method: str,
    path: str,
    *,
    params: dict[str, str] | None = None,
) -> Generator[ToolInvokeMessage, None, None]:
    api_key = str(tool.runtime.credentials.get("offmedian_api_key") or "")
    try:
        data = _request_json(method, api_key, path, params=params)
        yield tool.create_json_message(data)
    except OffMedianAPIError as exc:
        yield tool.create_text_message(str(exc))


def creator_path(handle: str) -> str:
    return f"/creators/{quote(normalize_handle(handle), safe='')}"

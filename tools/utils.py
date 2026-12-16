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
PRINTABLE_KEY_RE = re.compile(r"[\x21-\x7E]+")
INVALID_KEY_MSG = (
    "Invalid OffMedian API key format (must not contain whitespace or control characters)."
)
BEARER_RE = re.compile(r"Bearer\s+[^\s\"']+", re.IGNORECASE)
OM_TOKEN_RE = re.compile(r"om_live_[A-Za-z0-9_-]+")


class OffMedianAPIError(Exception):
    """Raised when the OffMedian API returns an error or cannot be reached."""


def sanitize_error_text(text: str, api_key: str = "") -> str:
    """Strip credential fragments and Bearer tokens from error messages."""
    out = text
    if api_key:
        for part in [api_key, *api_key.split()]:
            if len(part) >= 4:
                out = out.replace(part, "[REDACTED]")
    out = BEARER_RE.sub("Bearer [REDACTED]", out)
    out = OM_TOKEN_RE.sub("[REDACTED]", out)
    return out


def validate_key_format(api_key: Any) -> str:
    """Validate API key before header construction without echoing it."""
    raw = str(api_key or "")
    if not raw:
        raise OffMedianAPIError("OffMedian API key is missing.")
    if not PRINTABLE_KEY_RE.fullmatch(raw):
        raise OffMedianAPIError(INVALID_KEY_MSG)
    return raw


def _headers(api_key: str) -> dict[str, str]:
    validated = validate_key_format(api_key)
    return {
        "Authorization": f"Bearer {validated}",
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
    validated_key = validate_key_format(api_key)
    url = f"{API_BASE_URL}{path}"
    try:
        response = requests.request(
            method,
            url,
            params=params,
            headers=_headers(validated_key),
            timeout=timeout,
            allow_redirects=False,
        )
    except requests.RequestException as exc:
        raise OffMedianAPIError(
            f"OffMedian request error ({type(exc).__name__})."
        ) from None

    try:
        payload: Any = response.json()
    except ValueError:
        raise OffMedianAPIError(
            f"Unexpected non-JSON response (HTTP {response.status_code}) from OffMedian API."
        ) from None

    if not isinstance(payload, dict):
        raise OffMedianAPIError(
            f"Unexpected JSON payload type (HTTP {response.status_code}) from OffMedian API."
        )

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
        safe_msg = sanitize_error_text(f"{prefix}{msg}", validated_key)
        raise OffMedianAPIError(f"OffMedian API error ({response.status_code}): {safe_msg}")

    if not (200 <= response.status_code < 300) or payload.get("ok") is not True:
        err = payload.get("error") if isinstance(payload.get("error"), dict) else {}
        msg = err.get("message") or payload.get("detail") or payload.get("message")
        if isinstance(msg, str) and msg.strip():
            safe_msg = sanitize_error_text(msg.strip(), validated_key)
            raise OffMedianAPIError(
                f"Unexpected API response (HTTP {response.status_code}): {safe_msg}"
            )
        raise OffMedianAPIError(
            f"Unexpected API response (HTTP {response.status_code}) from OffMedian API."
        )

    if not isinstance(payload.get("data"), dict):
        raise OffMedianAPIError("Invalid OffMedian API response data.")

    return payload


def validate_api_key(api_key: str) -> dict[str, Any]:
    """Validate an OffMedian Bearer key against GET /api/v1/daily."""
    payload = _request_json("GET", api_key, "/daily", timeout=15)
    data = payload["data"]
    available_dates = data.get("availableDates")
    if "issue" not in data or not isinstance(available_dates, list):
        raise OffMedianAPIError("Invalid OffMedian API response data.")
    if any(not isinstance(item, dict) for item in available_dates):
        raise OffMedianAPIError("Invalid OffMedian API response data.")

    issue = data["issue"]
    if issue is not None:
        if not isinstance(issue, dict):
            raise OffMedianAPIError("Invalid OffMedian API response data.")
        date = issue.get("date")
        issue_number = issue.get("issueNumber")
        if (
            not isinstance(date, str)
            or not date.strip()
            or isinstance(issue_number, bool)
            or not isinstance(issue_number, int)
            or not isinstance(issue.get("topPosts"), list)
            or not isinstance(issue.get("topics"), list)
        ):
            raise OffMedianAPIError("Invalid OffMedian API response data.")
    return payload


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
        yield tool.create_text_message(sanitize_error_text(str(exc), api_key))


def creator_path(handle: str) -> str:
    return f"/creators/{quote(normalize_handle(handle), safe='')}"

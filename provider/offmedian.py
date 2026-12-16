from typing import Any

from dify_plugin import ToolProvider
from dify_plugin.errors.tool import ToolProviderCredentialValidationError

from tools.utils import OffMedianAPIError, validate_api_key


class OffMedianProvider(ToolProvider):
    """Credential validator for the OffMedian Dify tool plugin."""

    def _validate_credentials(self, credentials: dict[str, Any]) -> None:
        api_key = str(credentials.get("offmedian_api_key") or "").strip()
        if not api_key:
            raise ToolProviderCredentialValidationError("OffMedian API key is required.")
        try:
            validate_api_key(api_key)
        except OffMedianAPIError as exc:
            raise ToolProviderCredentialValidationError(str(exc)) from exc

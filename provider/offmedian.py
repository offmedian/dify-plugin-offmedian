from typing import Any

from dify_plugin import ToolProvider
from dify_plugin.errors.tool import ToolProviderCredentialValidationError

from tools.utils import (
    OffMedianAPIError,
    sanitize_error_text,
    validate_api_key,
    validate_key_format,
)


class OffMedianProvider(ToolProvider):
    """Credential validator for the OffMedian Dify tool plugin."""

    def _validate_credentials(self, credentials: dict[str, Any]) -> None:
        api_key = str(credentials.get("offmedian_api_key") or "")
        if not api_key:
            raise ToolProviderCredentialValidationError("OffMedian API key is required.")
        try:
            validate_key_format(api_key)
            validate_api_key(api_key)
        except OffMedianAPIError as exc:
            raise ToolProviderCredentialValidationError(
                sanitize_error_text(str(exc), api_key)
            ) from None

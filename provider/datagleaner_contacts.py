from typing import Any

import httpx
from dify_plugin import ToolProvider
from dify_plugin.errors.tool import ToolProviderCredentialValidationError


class DataGleanerContactsProvider(ToolProvider):
    def _validate_credentials(self, credentials: dict[str, Any]) -> None:
        token = (credentials.get("apify_api_token") or "").strip()
        if not token:
            raise ToolProviderCredentialValidationError("Apify API token is required.")
        try:
            response = httpx.get(
                "https://api.apify.com/v2/users/me",
                headers={"Authorization": f"Bearer {token}"},
                timeout=15,
            )
        except httpx.HTTPError as exc:
            raise ToolProviderCredentialValidationError(f"Could not reach Apify: {type(exc).__name__}") from exc
        if response.status_code != 200:
            raise ToolProviderCredentialValidationError("Apify rejected this API token.")

"""Vault API client package.

Provides:
- VaultApiClient: Async REST client for all Vault endpoints.
- VaultWebSocketClient: Persistent WebSocket connection for real-time events.
- Pydantic v2 models for typed API responses.
- Exception hierarchy for structured error handling.
"""

from .client import VaultApiClient, format_host_for_url, validate_host, validate_port
from .exceptions import VaultApiError, VaultAuthenticationError, VaultConnectionError
from .websocket import VaultWebSocketClient

__all__ = [
    "VaultApiClient",
    "VaultApiError",
    "VaultAuthenticationError",
    "VaultConnectionError",
    "VaultWebSocketClient",
    "format_host_for_url",
    "validate_host",
    "validate_port",
]

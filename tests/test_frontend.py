"""Tests for Vault Lovelace dashboard card frontend registration and cleanup."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from pytest_homeassistant.common import MockConfigEntry

from custom_components.vault.const import DOMAIN
from custom_components.vault.frontend import (
    _EXTRA_JS_URLS,
    _REGISTERED,
    _START_UNSUB,
    _STATIC_REGISTERED,
    FRONTEND_URL_BASE,
    _frontend_assets_info,
    _frontend_digest,
    async_register_frontend,
    async_unregister_frontend,
)
from homeassistant.components.frontend import DATA_EXTRA_MODULE_URL
from homeassistant.components.lovelace.const import LOVELACE_DATA
from homeassistant.components.lovelace.resources import ResourceStorageCollection
from homeassistant.core import CoreState, HomeAssistant
from homeassistant.exceptions import HomeAssistantError


def _enable_http_and_frontend(hass: HomeAssistant) -> AsyncMock:
    """Attach minimal http and frontend state to hass for frontend tests."""
    hass.config.components.update({"http", "frontend"})
    static_mock = AsyncMock()
    hass.http = MagicMock()
    hass.http.async_register_static_paths = static_mock
    hass.data.setdefault(DATA_EXTRA_MODULE_URL, set())
    return static_mock


def _make_storage_collection(items: list[dict[str, str]]) -> MagicMock:
    """Create a mock ResourceStorageCollection."""
    collection = MagicMock(spec=ResourceStorageCollection)
    collection.async_get_info = AsyncMock()
    collection.async_items = MagicMock(return_value=items)
    collection.async_create_item = AsyncMock()
    collection.async_update_item = AsyncMock()
    collection.async_delete_item = AsyncMock()
    return collection


def test_frontend_digest_missing_and_empty_dir(tmp_path: Path) -> None:
    """Missing or JS-less directories produce the 'none' sentinel digest."""
    assert _frontend_digest(tmp_path / "missing") == "none"

    empty_dir = tmp_path / "empty"
    empty_dir.mkdir()
    (empty_dir / "readme.txt").write_text("not js")
    assert _frontend_digest(empty_dir) == "none"


def test_frontend_digest_and_assets_info(tmp_path: Path) -> None:
    """Digest is deterministic and assets info lists only existing files."""
    (tmp_path / "vault-cards.js").write_text("console.log('vault');")
    digest_a, files = _frontend_assets_info(tmp_path, ("vault-cards.js", "missing.js"))
    digest_b = _frontend_digest(tmp_path)

    assert len(digest_a) == 8
    assert digest_a == digest_b
    assert files == ["vault-cards.js"]


async def test_register_skips_when_running_without_http_frontend(hass: HomeAssistant) -> None:
    """Do nothing when HA is already running and http/frontend are absent."""
    hass.set_state(CoreState.running)
    assert not {"http", "frontend"} <= hass.config.components

    await async_register_frontend(hass)

    assert not hass.data.get(_REGISTERED)
    assert _START_UNSUB not in hass.data


async def test_register_defers_until_started_and_cancels_on_unregister(hass: HomeAssistant) -> None:
    """Defer registration while starting, avoid duplicates, and cancel on unregister."""
    hass.set_state(CoreState.not_running)
    assert not {"http", "frontend"} <= hass.config.components

    unsub = MagicMock()
    captured_cb = None

    def _capture_at_started(_hass: HomeAssistant, callback_fn):
        nonlocal captured_cb
        captured_cb = callback_fn
        return unsub

    with patch("custom_components.vault.frontend.async_at_started", side_effect=_capture_at_started) as mock_at_started:
        await async_register_frontend(hass)
        # Second call before startup completes must not schedule a duplicate callback
        await async_register_frontend(hass)

    assert mock_at_started.call_count == 1
    assert _START_UNSUB in hass.data

    # Unregistering before startup cancels the deferred callback
    async_unregister_frontend(hass)
    unsub.assert_called_once()
    assert _START_UNSUB not in hass.data

    # Also test executing the deferred callback once components are ready
    static_mock = _enable_http_and_frontend(hass)
    assert captured_cb is not None
    await captured_cb(hass)
    static_mock.assert_awaited_once()
    assert hass.data.get(_REGISTERED) is True


async def test_register_and_unregister_fallback_extra_js_url(hass: HomeAssistant) -> None:
    """Fallback mode adds extra JS URL and unregister removes it cleanly."""
    static_mock = _enable_http_and_frontend(hass)

    await async_register_frontend(hass)

    assert hass.data.get(_REGISTERED) is True
    assert hass.data.get(_STATIC_REGISTERED) is True
    static_mock.assert_awaited_once()

    tracked = hass.data.get(_EXTRA_JS_URLS, [])
    assert len(tracked) == 1
    registered_url = tracked[0]
    assert registered_url.startswith(f"{FRONTEND_URL_BASE}/vault-cards.js?v=")
    assert registered_url in hass.data[DATA_EXTRA_MODULE_URL]

    # Repeat call is a no-op while already registered
    await async_register_frontend(hass)
    static_mock.assert_awaited_once()

    # Unregister removes the extra JS URL and clears _REGISTERED, keeping _STATIC_REGISTERED
    async_unregister_frontend(hass)
    assert registered_url not in hass.data[DATA_EXTRA_MODULE_URL]
    assert _REGISTERED not in hass.data
    assert _EXTRA_JS_URLS not in hass.data
    assert hass.data.get(_STATIC_REGISTERED) is True

    # Re-registering after unregister re-adds the extra JS URL without re-registering static paths
    await async_register_frontend(hass)
    static_mock.assert_awaited_once()
    assert registered_url in hass.data[DATA_EXTRA_MODULE_URL]
    assert hass.data.get(_REGISTERED) is True


async def test_unregister_ignores_already_removed_extra_js_url(hass: HomeAssistant) -> None:
    """Unregister tolerates missing frontend key or already-removed URL."""
    _enable_http_and_frontend(hass)
    await async_register_frontend(hass)

    # Simulate URL already removed from frontend store
    hass.data[DATA_EXTRA_MODULE_URL].clear()
    async_unregister_frontend(hass)
    assert _REGISTERED not in hass.data

    # Simulate DATA_EXTRA_MODULE_URL missing completely
    hass.data[_EXTRA_JS_URLS] = [f"{FRONTEND_URL_BASE}/vault-cards.js?v=1"]
    hass.data.pop(DATA_EXTRA_MODULE_URL, None)
    async_unregister_frontend(hass)
    assert _EXTRA_JS_URLS not in hass.data


async def test_register_lovelace_storage_create_update_and_cleanup(hass: HomeAssistant) -> None:
    """Storage mode creates new resources, updates stale ones, and prunes legacy bundles."""
    _enable_http_and_frontend(hass)
    collection = _make_storage_collection(
        [
            {"id": "legacy", "url": f"{FRONTEND_URL_BASE}/vault-dashboard-cards.js?v=old", "res_type": "module"},
        ]
    )
    hass.data[LOVELACE_DATA] = SimpleNamespace(resources=collection)

    await async_register_frontend(hass)

    collection.async_get_info.assert_awaited_once()
    collection.async_delete_item.assert_awaited_once_with("legacy")
    collection.async_create_item.assert_awaited_once()
    created_payload = collection.async_create_item.call_args.args[0]
    assert created_payload["res_type"] == "module"
    assert created_payload["url"].startswith(f"{FRONTEND_URL_BASE}/vault-cards.js?v=")
    assert _EXTRA_JS_URLS not in hass.data

    # Simulate reload when an older version URL exists in storage
    async_unregister_frontend(hass)
    collection_update = _make_storage_collection(
        [
            {"id": "current", "url": f"{FRONTEND_URL_BASE}/vault-cards.js?v=outdated", "res_type": "js"},
        ]
    )
    hass.data[LOVELACE_DATA] = SimpleNamespace(resources=collection_update)

    await async_register_frontend(hass)
    collection_update.async_update_item.assert_awaited_once()
    update_id, update_payload = collection_update.async_update_item.call_args.args
    assert update_id == "current"
    assert update_payload["res_type"] == "module"
    assert update_payload["url"].startswith(f"{FRONTEND_URL_BASE}/vault-cards.js?v=")


@pytest.mark.parametrize("error_cls", [HomeAssistantError, OSError])
async def test_register_handles_static_path_errors(
    hass: HomeAssistant,
    error_cls: type[Exception],
) -> None:
    """Errors during static path registration are logged and do not mark frontend registered."""
    static_mock = _enable_http_and_frontend(hass)
    static_mock.side_effect = error_cls("boom")

    await async_register_frontend(hass)

    assert not hass.data.get(_REGISTERED)
    assert not hass.data.get(_STATIC_REGISTERED)


async def test_entry_lifecycle_unregisters_only_on_last_entry_and_reregisters_on_reload(
    hass: HomeAssistant,
    mock_api_client: MagicMock,
    mock_websocket: MagicMock,
) -> None:
    """Extra JS URL is removed only when the last config entry unloads, and restored on reload."""
    _enable_http_and_frontend(hass)

    entry1 = MockConfigEntry(
        domain=DOMAIN,
        title="Vault 1",
        data={"host": "192.168.1.100", "port": 24085},
        unique_id="192.168.1.100:24085",
    )
    entry2 = MockConfigEntry(
        domain=DOMAIN,
        title="Vault 2",
        data={"host": "192.168.1.101", "port": 24085},
        unique_id="192.168.1.101:24085",
    )
    entry1.add_to_hass(hass)

    with (
        patch("custom_components.vault.VaultApiClient", return_value=mock_api_client),
        patch("custom_components.vault.VaultWebSocketClient", return_value=mock_websocket),
    ):
        assert await hass.config_entries.async_setup(entry1.entry_id)
        await hass.async_block_till_done()
        entry2.add_to_hass(hass)
        assert await hass.config_entries.async_setup(entry2.entry_id)
        await hass.async_block_till_done()

        urls = list(hass.data.get(_EXTRA_JS_URLS, []))
        assert len(urls) == 1
        assert urls[0] in hass.data[DATA_EXTRA_MODULE_URL]

        # Unloading entry1 while entry2 is still loaded keeps the frontend URL registered
        assert await hass.config_entries.async_unload(entry1.entry_id)
        await hass.async_block_till_done()
        assert urls[0] in hass.data[DATA_EXTRA_MODULE_URL]
        assert hass.data.get(_REGISTERED) is True

        # Unloading the last remaining entry (entry2) removes the extra JS URL
        assert await hass.config_entries.async_unload(entry2.entry_id)
        await hass.async_block_till_done()
        assert urls[0] not in hass.data[DATA_EXTRA_MODULE_URL]
        assert _REGISTERED not in hass.data

        # Reloading / setting up entry1 again cleanly re-registers the extra JS URL
        assert await hass.config_entries.async_setup(entry1.entry_id)
        await hass.async_block_till_done()
        assert urls[0] in hass.data[DATA_EXTRA_MODULE_URL]
        assert hass.data.get(_REGISTERED) is True

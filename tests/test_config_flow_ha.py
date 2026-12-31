"""Configuration flows through Home Assistant's real config-entry manager.

Entry setup/reload is intercepted and a real aiohttp session replaces HA's
network-discovery session factory. Pairing uses the shipped client and a local
HTTP server. HA performs form handling, duplicate detection, entry creation and
updates. No Home Assistant classes or flow helpers are stubbed.
"""

from tempfile import TemporaryDirectory
from types import MappingProxyType
import unittest
from unittest.mock import AsyncMock, patch

from aiohttp import web

from tests.ha_test_support import HOME_ASSISTANT_AVAILABLE, HOME_ASSISTANT_SKIP_REASON
from tests.http_test_support import local_session
from tests.test_native_integration_client import STATUS, TOKEN, server


DOMAIN = "proton_drive_backup"
OLD_DATA = {"backend_url": "http://previous-app:8100", "integration_token": "previous-token-0123456789-abcdefgh"}


@unittest.skipUnless(HOME_ASSISTANT_AVAILABLE, HOME_ASSISTANT_SKIP_REASON)
class HomeAssistantConfigFlowTest(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        from homeassistant import loader
        from homeassistant.config_entries import ConfigEntries
        from homeassistant.core import HomeAssistant

        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.hass = HomeAssistant(temporary.name)
        self.addAsyncCleanup(self.hass.async_stop, force=True)
        loader.async_setup(self.hass)
        self.hass.config_entries = ConfigEntries(self.hass, {})
        await self.hass.config_entries.async_initialize()
        integration = await loader.async_get_integration(self.hass, DOMAIN)
        await integration.async_get_platform("config_flow")
        # The test has no running HA network/zeroconf integration. Use an actual
        # HTTP client rather than initialize discovery on the developer's LAN.
        session = local_session()
        self.addAsyncCleanup(session.close)
        session_factory = patch(
            "custom_components.proton_drive_backup.config_flow.async_get_clientsession",
            return_value=session,
        )
        session_factory.start()
        self.addCleanup(session_factory.stop)
        # A flow test ends at the setup/reload boundary. Runtime agent setup is
        # exercised separately in test_native_integration_ha.py.
        setup = patch.object(self.hass.config_entries, "async_setup", new=AsyncMock(return_value=True))
        setup.start()
        self.addCleanup(setup.stop)
        reload = patch.object(self.hass.config_entries, "async_schedule_reload")
        self.reload = reload.start()
        self.addCleanup(reload.stop)

    async def add_entry(self):
        from homeassistant.config_entries import ConfigEntry

        entry = ConfigEntry(
            domain=DOMAIN, title="My existing destination", version=1, minor_version=1,
            data=OLD_DATA, options={}, discovery_keys=MappingProxyType({}),
            source="user", subentries_data=None, unique_id=STATUS["installation_id"],
        )
        await self.hass.config_entries.async_add(entry)
        return entry

    async def start(self, source="user", entry=None):
        context = {"source": source}
        if entry is not None:
            context.update(entry_id=entry.entry_id, unique_id=entry.unique_id)
        return await self.hass.config_entries.flow.async_init(
            DOMAIN, context=context, data=dict(entry.data) if source == "reauth" else None,
        )

    async def submit(self, form, url, token=TOKEN):
        return await self.hass.config_entries.flow.async_configure(
            form["flow_id"], {"backend_url": url, "integration_token": token},
        )

    async def test_user_form_creates_an_entry_with_verified_identity_and_trimmed_values(self):
        async def health(request):
            return web.json_response(STATUS)

        form = await self.start()
        self.assertEqual(form["type"], "form")
        self.assertEqual(form["step_id"], "user")
        self.assertEqual(form["errors"], {})
        self.assertEqual(
            form["data_schema"]({"integration_token": TOKEN}),
            {"backend_url": "http://adc40830-proton-drive-backup:8100", "integration_token": TOKEN},
        )
        async with server(web.get("/v1/status", health)) as url:
            result = await self.submit(form, f"  {url}  ", f"  {TOKEN}  ")
        self.assertEqual(result["type"], "create_entry")
        self.assertEqual(result["title"], "Proton Drive")
        entry = result["result"]
        self.assertIs(self.hass.config_entries.async_get_entry(entry.entry_id), entry)
        self.assertEqual(entry.unique_id, "a3126fd169234a48922b70020fb26bed")
        self.assertEqual(dict(entry.data), {"backend_url": url, "integration_token": TOKEN})
        self.assertEqual(len(self.hass.config_entries.async_entries(DOMAIN)), 1)

    async def test_duplicate_installation_cannot_replace_the_existing_destination(self):
        entry = await self.add_entry()

        async def health(request):
            return web.json_response(STATUS)

        async with server(web.get("/v1/status", health)) as url:
            result = await self.submit(await self.start(), url)
        self.assertEqual(result["type"], "abort")
        self.assertEqual(result["reason"], "already_configured")
        self.assertEqual(self.hass.config_entries.async_entries(DOMAIN), [entry])
        self.assertEqual(dict(entry.data), OLD_DATA)
        self.reload.assert_not_called()

    async def test_pairing_errors_keep_the_form_open_without_creating_entries(self):
        # Replacing a specific exception mapping or accepting an unverified
        # status would incorrectly create an entry or display the wrong error.
        cases = (
            ("unsafe address", "ftp://localhost:8100", TOKEN, 200, STATUS, {"backend_url": "invalid_url"}),
            ("malformed token", None, "short", 200, STATUS, {"integration_token": "invalid_auth"}),
            ("rejected token", None, "x" * 40, 200, STATUS, {"integration_token": "invalid_auth"}),
            ("unavailable app", None, TOKEN, 503, {}, {"base": "cannot_connect"}),
            ("invalid identity", None, TOKEN, 200, {**STATUS, "installation_id": "invalid"}, {"base": "invalid_backend_response"}),
            ("unsupported API", None, TOKEN, 200, {**STATUS, "api_version": 2}, {"base": "invalid_backend_response"}),
            ("signed out status", None, TOKEN, 200, {**STATUS, "connected": False}, {"base": "authentication_required"}),
            ("signed out error", None, TOKEN, 502, {"error": "authentication_required"}, {"base": "authentication_required"}),
            ("other backend error", None, TOKEN, 502, {"error": "storage_failed"}, {"base": "invalid_backend_response"}),
        )
        for label, configured_url, token, status_code, body, errors in cases:
            with self.subTest(case=label):
                async def health(request):
                    return web.json_response(body, status=status_code)

                async with server(web.get("/v1/status", health)) as url:
                    result = await self.submit(await self.start(), configured_url or url, token)
                self.assert_pairing_error(result, errors)

    def assert_pairing_error(self, result, errors):
        try:
            self.assertEqual(result["type"], "form")
            self.assertEqual(result["step_id"], "user")
            self.assertEqual(result["errors"], errors)
            self.assertEqual(self.hass.config_entries.async_entries(DOMAIN), [])
        finally:
            if result.get("type") == "form":
                self.hass.config_entries.flow.async_abort(result["flow_id"])

    async def test_failed_pairing_assertion_closes_the_flow(self):
        result = await self.submit(await self.start(), "ftp://localhost:8100", TOKEN)
        self.assertEqual(result["errors"], {"backend_url": "invalid_url"})
        # Deliberately fail the same check used by the pairing subtests.
        with self.assertRaises(AssertionError):
            self.assert_pairing_error(result, {})
        self.assertEqual(self.hass.config_entries.flow.async_progress_by_handler(DOMAIN), [])

    async def test_reauth_updates_the_same_entry_and_schedules_reload(self):
        await self.assert_successful_update("reauth", "reauth_confirm", "reauth_successful")

    async def test_reconfigure_updates_the_same_entry_and_schedules_reload(self):
        await self.assert_successful_update("reconfigure", "reconfigure", "reconfigure_successful")

    async def assert_successful_update(self, source, step, reason):
        entry = await self.add_entry()

        async def health(request):
            return web.json_response(STATUS)

        form = await self.start(source, entry)
        self.assertEqual(form["type"], "form")
        self.assertEqual(form["step_id"], step)
        self.assertEqual(form["data_schema"]({"integration_token": TOKEN})["backend_url"], OLD_DATA["backend_url"])
        async with server(web.get("/v1/status", health)) as url:
            result = await self.submit(form, f" {url} ", f" {TOKEN} ")
        self.assertEqual(result["type"], "abort")
        self.assertEqual(result["reason"], reason)
        self.assertEqual(self.hass.config_entries.async_entries(DOMAIN), [entry])
        self.assertIs(self.hass.config_entries.async_get_entry(entry.entry_id), entry)
        self.assertEqual(entry.unique_id, STATUS["installation_id"])
        self.assertEqual(entry.title, "My existing destination")
        self.assertEqual(dict(entry.data), {"backend_url": url, "integration_token": TOKEN})
        self.reload.assert_called_once_with(entry.entry_id)

    async def test_reauth_and_reconfigure_reject_a_different_app_without_updating(self):
        entry = await self.add_entry()

        async def health(request):
            return web.json_response({**STATUS, "installation_id": "b" * 32})

        for source in ("reauth", "reconfigure"):
            with self.subTest(source=source):
                async with server(web.get("/v1/status", health)) as url:
                    result = await self.submit(await self.start(source, entry), url)
                self.assertEqual(result["type"], "abort")
                self.assertEqual(result["reason"], "unique_id_mismatch")
                self.assertEqual(dict(entry.data), OLD_DATA)
                self.assertEqual(entry.unique_id, STATUS["installation_id"])
                self.assertEqual(self.hass.config_entries.async_entries(DOMAIN), [entry])
        self.reload.assert_not_called()

    async def test_reauth_and_reconfigure_allow_retry_after_invalid_token(self):
        entry = await self.add_entry()

        async def health(request):
            return web.json_response(STATUS)

        for source, step, reason in (
            ("reauth", "reauth_confirm", "reauth_successful"),
            ("reconfigure", "reconfigure", "reconfigure_successful"),
        ):
            with self.subTest(source=source):
                previous = dict(entry.data)
                async with server(web.get("/v1/status", health)) as url:
                    error = await self.submit(await self.start(source, entry), url, "x" * 40)
                    self.assertEqual(error["type"], "form")
                    self.assertEqual(error["step_id"], step)
                    self.assertEqual(error["errors"], {"integration_token": "invalid_auth"})
                    self.assertEqual(dict(entry.data), previous)
                    self.reload.assert_not_called()
                    result = await self.submit(error, url)
                self.assertEqual(result["reason"], reason)
                self.assertEqual(dict(entry.data), {"backend_url": url, "integration_token": TOKEN})
                self.reload.assert_called_once_with(entry.entry_id)
                self.reload.reset_mock()

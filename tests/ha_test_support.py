"""Opt-in Home Assistant dependency checks shared by the real-HA suites."""

from importlib.util import find_spec
import os


HOME_ASSISTANT_AVAILABLE = find_spec("homeassistant") is not None
if not HOME_ASSISTANT_AVAILABLE and os.environ.get("PROTON_BACKUP_REQUIRE_HA") == "1":
    raise RuntimeError(
        "PROTON_BACKUP_REQUIRE_HA=1 requires an installed Home Assistant Core. "
        "Install the documented HA test requirements before running this suite."
    )

HOME_ASSISTANT_SKIP_REASON = (
    "Home Assistant Core is not installed; transport-only test run. "
    "Set PROTON_BACKUP_REQUIRE_HA=1 to require the HA suites."
)

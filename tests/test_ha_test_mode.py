"""The required-HA test command must not succeed by skipping every adapter."""

import os
from pathlib import Path
import subprocess
import sys
import unittest


class HomeAssistantTestModeTest(unittest.TestCase):
    def run_without_homeassistant(self, *, required):
        # Hide only the optional dependency, including on developer machines
        # where it is installed. No Home Assistant classes are replaced.
        code = """
import importlib.util
import unittest
original = importlib.util.find_spec
importlib.util.find_spec = lambda name, *a, **k: None if name == 'homeassistant' else original(name, *a, **k)
suite = unittest.defaultTestLoader.loadTestsFromName('tests.test_native_integration_ha')
result = unittest.TextTestRunner().run(suite)
raise SystemExit(not result.wasSuccessful())
"""
        env = dict(os.environ)
        env.pop("PROTON_BACKUP_REQUIRE_HA", None)
        if required:
            env["PROTON_BACKUP_REQUIRE_HA"] = "1"
        return subprocess.run(
            [sys.executable, "-B", "-c", code],
            cwd=Path(__file__).resolve().parents[1], env=env,
            capture_output=True, text=True, timeout=30,
        )

    def test_required_mode_fails_when_homeassistant_is_missing(self):
        result = self.run_without_homeassistant(required=True)
        self.assertNotEqual(result.returncode, 0, result.stderr)
        self.assertIn("PROTON_BACKUP_REQUIRE_HA=1", result.stderr)

    def test_transport_only_mode_explicitly_reports_optional_ha_skips(self):
        result = self.run_without_homeassistant(required=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("OK (skipped=", result.stderr)

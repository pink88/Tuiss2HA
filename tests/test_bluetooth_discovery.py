"""Regression checks for the Bluetooth discovery manifest."""

import json
import unittest
from pathlib import Path


MANIFEST = (
    Path(__file__).resolve().parents[1]
    / "custom_components"
    / "tuiss2ha"
    / "manifest.json"
)


class TestBluetoothDiscovery(unittest.TestCase):
    """Keep discovery restricted to the intended advertisement matchers."""

    def setUp(self):
        self.matchers = json.loads(MANIFEST.read_text(encoding="utf-8"))["bluetooth"]

    def test_verified_models_require_manufacturer_id(self):
        """Name-only rules must not admit unrelated BLE advertisements."""
        for model in ("TS2600", "TS2900", "TS5001", "TS5101"):
            with self.subTest(model=model):
                self.assertEqual(
                    [rule for rule in self.matchers if rule.get("local_name") == model],
                    [
                        {
                            "local_name": model,
                            "manufacturer_id": 89,
                            "connectable": True,
                        }
                    ],
                )

    def test_unverified_models_keep_existing_discovery(self):
        """Do not restrict models without confirmed advertisement evidence."""
        for model in ("TS3000", "TS5200", "TS5300"):
            with self.subTest(model=model):
                self.assertEqual(
                    [rule for rule in self.matchers if rule.get("local_name") == model],
                    [{"local_name": model, "connectable": True}],
                )

    def test_no_alternative_broad_matchers(self):
        """An additional matcher must not bypass the manufacturer filter."""
        self.assertCountEqual(
            [rule["local_name"] for rule in self.matchers],
            ["TS2600", "TS2900", "TS5001", "TS3000", "TS5101", "TS5200", "TS5300"],
        )


if __name__ == "__main__":
    unittest.main()

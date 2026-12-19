from __future__ import annotations

import unittest

from tools.configuration_lifecycle import is_available_on_source_date


class ConfigurationLifecycleTests(unittest.TestCase):
    def test_retired_configuration_remains_valid_for_older_source(self) -> None:
        configuration = {
            "status": "inactive",
            "notes": "Not listed in current Polish cennik effective 2026-12-08; retained as historical.",
        }
        self.assertTrue(is_available_on_source_date(configuration, "2026-07-03"))
        self.assertFalse(is_available_on_source_date(configuration, "2026-12-08"))
        self.assertFalse(is_available_on_source_date(configuration, "2026-12-19"))

    def test_new_configuration_is_not_backdated_to_older_source(self) -> None:
        configuration = {
            "status": "active",
            "notes": "Current Polish MY26 cennik effective 2026-12-08; introduced in this edition.",
        }
        self.assertFalse(is_available_on_source_date(configuration, "2025-12-17"))
        self.assertFalse(is_available_on_source_date(configuration, "2026-12-07"))
        self.assertTrue(is_available_on_source_date(configuration, "2026-12-08"))

    def test_active_configuration_without_lifecycle_boundary_is_valid(self) -> None:
        self.assertTrue(
            is_available_on_source_date(
                {"status": "active", "notes": "Page-1 catalogue combination."},
                "2026-04-01",
            )
        )

    def test_unknown_inactive_lifecycle_fails_closed(self) -> None:
        self.assertFalse(
            is_available_on_source_date(
                {"status": "inactive", "notes": "Historical configuration."},
                "2026-04-01",
            )
        )


if __name__ == "__main__":
    unittest.main()

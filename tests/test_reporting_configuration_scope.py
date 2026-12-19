from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path
from types import ModuleType

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

from reporting.configuration_scope import (  # noqa: E402
    ConfigurationScopeError,
    resolve_configuration_scope,
)
from reporting.configuration_scope_runtime import (  # noqa: E402
    selected_configuration_reader,
)


class HistoricalConfigurationScopeTests(unittest.TestCase):
    def setUp(self) -> None:
        self.configurations = [
            {"code": "model_active_a", "status": "active"},
            {"code": "model_inactive_b", "status": "inactive"},
            {"code": "model_active_c", "status": "active"},
        ]

    def test_explicit_any_scope_preserves_mixed_current_statuses(self) -> None:
        spec = {
            "configuration_scope": "explicit_subset",
            "configuration_status": "any",
            "configurations": [
                {"configuration_code": "model_active_a", "source_code": "source_a"},
                {"configuration_code": "model_inactive_b", "source_code": "source_b"},
            ],
        }
        scope = resolve_configuration_scope(spec, self.configurations)
        self.assertEqual(scope.selected_codes, ("model_active_a", "model_inactive_b"))
        self.assertEqual(scope.status_codes, ("model_active_a", "model_active_c", "model_inactive_b"))
        self.assertEqual(scope.excluded_codes, ("model_active_c",))

    def test_historical_reader_limits_rows_to_explicit_subset(self) -> None:
        spec = {
            "configuration_scope": "explicit_subset",
            "configuration_status": "any",
            "configurations": [
                {"configuration_code": "model_active_a", "source_code": "source_a"},
                {"configuration_code": "model_inactive_b", "source_code": "source_b"},
            ],
        }
        scope = resolve_configuration_scope(spec, self.configurations)
        module = ModuleType("stub")
        module.read_csv = lambda _path: [dict(row) for row in self.configurations]  # type: ignore[attr-defined]
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / "data" / "master" / "configurations.csv"
            with selected_configuration_reader(module, root, scope):
                rows = module.read_csv(path)  # type: ignore[attr-defined]
        self.assertEqual([row["code"] for row in rows], ["model_active_a", "model_inactive_b"])
        self.assertEqual({row["status"] for row in rows}, {"any"})

    def test_active_scope_still_rejects_inactive_configuration(self) -> None:
        spec = {
            "configuration_scope": "explicit_subset",
            "configuration_status": "active",
            "configurations": [
                {"configuration_code": "model_inactive_b", "source_code": "source_b"},
            ],
        }
        with self.assertRaises(ConfigurationScopeError):
            resolve_configuration_scope(spec, self.configurations)


if __name__ == "__main__":
    unittest.main()

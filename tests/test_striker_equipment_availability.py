from __future__ import annotations

import unittest
from collections import Counter

from tools.import_striker_equipment_availability import (
    EXPECTED_ATTRIBUTES,
    EXPECTED_ROWS,
    EXPECTED_STATUS_COUNTS,
    CONFIGURATION_VERSIONS,
    generated_rows,
    load_spec,
)


class StrikerEquipmentAvailabilityImportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.spec = load_spec()
        cls.rows = generated_rows()

    def test_exact_matrix_scope(self) -> None:
        self.assertEqual(len(CONFIGURATION_VERSIONS), 11)
        self.assertEqual(len(self.spec), EXPECTED_ROWS)
        self.assertEqual(len({row["attribute_code"] for row in self.spec}), EXPECTED_ATTRIBUTES)
        self.assertEqual(len(self.rows), EXPECTED_ROWS)

    def test_every_configuration_has_complete_matrix(self) -> None:
        counts = Counter(row["configuration_code"] for row in self.spec)
        self.assertEqual(counts, Counter({code: EXPECTED_ATTRIBUTES for code in CONFIGURATION_VERSIONS}))

    def test_source_status_distribution(self) -> None:
        self.assertEqual(dict(Counter(row["availability_status"] for row in self.spec)), EXPECTED_STATUS_COUNTS)

    def test_hdc_four_by_four_qualifier_is_respected(self) -> None:
        hdc = {row["configuration_code"]: row["availability_status"] for row in self.spec if row["attribute_code"] == "hill_descent_control"}
        self.assertEqual(hdc["striker_expression_hybrid150_4x4_automatic"], "standard")
        self.assertEqual(hdc["striker_journey_hybrid150_4x4_automatic"], "standard")
        self.assertEqual(hdc["striker_expression_mildhybridg140_4x2_manual"], "not_available")
        self.assertEqual(hdc["striker_journey_hybrid155_4x2_automatic"], "not_available")

    def test_48v_passenger_seat_height_exception_is_respected(self) -> None:
        values = {row["configuration_code"]: row["availability_status"] for row in self.spec if row["attribute_code"] == "passenger_seat_height_adjustment"}
        self.assertEqual(values["striker_extreme_hybrid155_4x2_automatic"], "standard")
        self.assertEqual(values["striker_journey_hybrid155_4x2_automatic"], "standard")
        self.assertEqual(values["striker_extreme_hybrid150_4x4_automatic"], "not_available")

    def test_package_components_are_not_promoted_to_standard(self) -> None:
        values = {(row["configuration_code"], row["attribute_code"]): row["availability_status"] for row in self.spec}
        self.assertEqual(values[("striker_expression_mildhybridg140_4x2_manual", "navigation_system")], "package")
        self.assertEqual(values[("striker_extreme_hybrid155_4x2_automatic", "wireless_charging")], "package")
        self.assertEqual(values[("striker_journey_hybrid155_4x2_automatic", "heated_front_seats")], "standard")
        self.assertEqual(values[("striker_expression_hybrid155_4x2_automatic", "360_camera_system")], "package")

    def test_fog_lights_optional_marker_is_preserved(self) -> None:
        values = {row["configuration_code"]: row["availability_status"] for row in self.spec if row["attribute_code"] == "fog_lights_front"}
        self.assertEqual(values["striker_expression_hybrid155_4x2_automatic"], "optional")
        self.assertEqual(values["striker_extreme_hybrid155_4x2_automatic"], "standard")
        self.assertEqual(values["striker_essential_mildhybridg140_4x2_manual"], "not_available")


if __name__ == "__main__":
    unittest.main()

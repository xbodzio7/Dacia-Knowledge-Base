from __future__ import annotations

import contextlib
import csv
import io
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools import import_current_configurator_pdfs_completion_20260809 as importer

ROOT = Path(__file__).resolve().parents[1]
TARGETS = {
    "sandero_stepway_iii_expression_ecog120_manual",
    "sandero_stepway_iii_expression_ecog120_automatic",
    "sandero_stepway_iii_extreme_ecog120_manual",
    "sandero_stepway_iii_extreme_ecog120_automatic",
}
MASTER_FILES = (
    "attributes.csv",
    "configuration_attribute_values.csv",
    "configuration_attribute_value_ranges.csv",
    "configuration_attribute_availability.csv",
    "configuration_cargo_volume_contexts.csv",
)


class StepwaySteeringWheelMaterialImportTests(unittest.TestCase):
    def test_exact_stepway_material_values_are_imported_once(self) -> None:
        with tempfile.TemporaryDirectory(prefix="stepway-steering-material-") as temp_dir:
            temp_root = Path(temp_dir)
            temp_master = temp_root / "data" / "master"
            temp_master.mkdir(parents=True)
            for name in MASTER_FILES:
                shutil.copy2(ROOT / "data" / "master" / name, temp_master / name)

            values_path = temp_master / "configuration_attribute_values.csv"
            with values_path.open("r", encoding="utf-8-sig", newline="") as handle:
                reader = csv.DictReader(handle)
                fields = list(reader.fieldnames or [])
                rows = list(reader)

            # Simulate the pre-import master state while retaining every unrelated row.
            rows = [
                row for row in rows
                if not (
                    row["configuration_code"] in TARGETS
                    and row["attribute_code"] == "steering_wheel_material"
                    and row["source_code"].startswith("src_pl_cfgpdf_sandero_stepway_")
                )
            ]
            with values_path.open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
                writer.writeheader()
                writer.writerows(rows)

            report_path = temp_root / "stepway-import-report.json"
            with (
                patch.object(importer, "MASTER", temp_master),
                patch.object(
                    importer,
                    "LEDGER",
                    ROOT / "project" / "sources" / "dacia-pl-configurator-native-pdf-page-ledger-20260809.json",
                ),
                patch.object(importer, "REPORT", report_path),
            ):
                with contextlib.redirect_stdout(io.StringIO()):
                    first = importer.build(apply=True)

                # The shared completion importer may also close unrelated, already-registered gaps
                # in this isolated temporary copy. Verify the four target observations below;
                # do not mistake the importer-wide count for this package-specific count.
                self.assertGreaterEqual(first["summary"]["values_added"], 4)
                self.assertEqual(first["summary"]["deferred_total"], 0)

                with values_path.open("r", encoding="utf-8-sig", newline="") as handle:
                    imported = list(csv.DictReader(handle))

                material_rows = [
                    row for row in imported
                    if row["configuration_code"] in TARGETS
                    and row["attribute_code"] == "steering_wheel_material"
                    and row["value"] == "eco_leather"
                    and row["observation_date"] == "2026-08-09"
                ]
                self.assertEqual(
                    {row["configuration_code"] for row in material_rows},
                    TARGETS,
                )
                self.assertEqual(len(material_rows), 4)
                for row in material_rows:
                    self.assertEqual(
                        row["source_code"],
                        f"src_pl_cfgpdf_{row['configuration_code']}_20260809",
                    )
                    self.assertIn("page 3: kierownica pokryta skórą ekologiczną", row["notes"])

                with contextlib.redirect_stdout(io.StringIO()):
                    second = importer.build(apply=True)
                self.assertEqual(second["summary"].get("values_added", 0), 0)

                with values_path.open("r", encoding="utf-8-sig", newline="") as handle:
                    final_rows = list(csv.DictReader(handle))
                self.assertEqual(
                    sum(
                        row["configuration_code"] in TARGETS
                        and row["attribute_code"] == "steering_wheel_material"
                        and row["value"] == "eco_leather"
                        for row in final_rows
                    ),
                    4,
                )


if __name__ == "__main__":
    unittest.main()

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import import_configuration_values as importer  # noqa: E402

PACKAGE = ROOT / "project" / "packages" / "striker_my26_page4_upholstery_variant_20261224_001"
UPHOLSTERY_SPEC = PACKAGE / "proposed_import_specs" / "upholstery_variant.json"
DRIVE_TYPE_SPEC = PACKAGE / "proposed_import_specs" / "drive_type.json"
FUEL_TYPE_SPEC = PACKAGE / "proposed_import_specs" / "fuel_type_lpg_petrol.json"
PAGE4_EVIDENCE = PACKAGE / "evidence" / "page4-review.json"
PAGE6_DRIVE_EVIDENCE = PACKAGE / "evidence" / "page6-drive-type-review.json"
PAGE6_FUEL_EVIDENCE = PACKAGE / "evidence" / "page6-fuel-type-review.json"

EXPECTED_UPHOLSTERY = {
    "striker_essential_mildhybridg140_4x2_manual": "specjalna czarna tapicerka materiałowa",
    "striker_expression_mildhybridg140_4x2_manual": "specjalna czarno szara tapicerka materiałowa",
    "striker_expression_mildhybridg140_4x2_automatic": "specjalna czarno szara tapicerka materiałowa",
    "striker_expression_hybrid150_4x4_automatic": "specjalna czarno szara tapicerka materiałowa",
    "striker_expression_hybrid155_4x2_automatic": "specjalna czarno szara tapicerka materiałowa",
    "striker_extreme_mildhybridg140_4x2_automatic": "specjalna tapicerka z czarno‑niebieskiego tworzywa MicroCloud",
    "striker_extreme_hybrid150_4x4_automatic": "specjalna tapicerka z czarno‑niebieskiego tworzywa MicroCloud",
    "striker_extreme_hybrid155_4x2_automatic": "specjalna tapicerka z czarno‑niebieskiego tworzywa MicroCloud",
    "striker_journey_mildhybridg140_4x2_automatic": "specjalna tapicerka z czarno‑niebieskiego tworzywa MicroCloud",
    "striker_journey_hybrid150_4x4_automatic": "specjalna tapicerka z czarno‑niebieskiego tworzywa MicroCloud",
    "striker_journey_hybrid155_4x2_automatic": "specjalna tapicerka z czarno‑niebieskiego tworzywa MicroCloud",
}

EXPECTED_DRIVE_TYPE = {
    "striker_essential_mildhybridg140_4x2_manual": "4x2",
    "striker_expression_mildhybridg140_4x2_manual": "4x2",
    "striker_expression_mildhybridg140_4x2_automatic": "4x2",
    "striker_extreme_mildhybridg140_4x2_automatic": "4x2",
    "striker_journey_mildhybridg140_4x2_automatic": "4x2",
    "striker_expression_hybrid150_4x4_automatic": "4x4",
    "striker_extreme_hybrid150_4x4_automatic": "4x4",
    "striker_journey_hybrid150_4x4_automatic": "4x4",
    "striker_expression_hybrid155_4x2_automatic": "4x2",
    "striker_extreme_hybrid155_4x2_automatic": "4x2",
    "striker_journey_hybrid155_4x2_automatic": "4x2",
}

EXPECTED_FUEL_TYPE = {
    "striker_essential_mildhybridg140_4x2_manual": "lpg_petrol",
    "striker_expression_mildhybridg140_4x2_manual": "lpg_petrol",
    "striker_expression_mildhybridg140_4x2_automatic": "lpg_petrol",
    "striker_extreme_mildhybridg140_4x2_automatic": "lpg_petrol",
    "striker_journey_mildhybridg140_4x2_automatic": "lpg_petrol",
}


class StrikerPage4And6ResidualImportTests(unittest.TestCase):
    def _assert_missing(self, spec_path: Path, expected: dict[str, str], expected_id: int) -> None:
        spec = importer.load_spec(spec_path)
        self.assertEqual(spec.observation_date, "2026-11-02")
        self.assertEqual(spec.id_start, expected_id)
        self.assertEqual(
            {row.configuration_code: row.value for row in spec.rows},
            expected,
        )
        plan = importer.plan_import(ROOT, spec)
        self.assertEqual(len(plan.expected_rows), len(expected))
        self.assertEqual(len(plan.existing_rows), 0)
        self.assertEqual(len(plan.missing_rows), len(expected))

    def test_exact_11_upholstery_values_are_missing_and_conflict_free(self) -> None:
        spec = importer.load_spec(UPHOLSTERY_SPEC)
        self.assertEqual(spec.attribute_code, "upholstery_variant")
        self.assertEqual(spec.source_page, 4)
        self._assert_missing(UPHOLSTERY_SPEC, EXPECTED_UPHOLSTERY, 9327)

    def test_exact_11_drive_type_values_use_the_active_controlled_enum(self) -> None:
        spec = importer.load_spec(DRIVE_TYPE_SPEC)
        self.assertEqual(spec.attribute_code, "drive_type")
        self.assertEqual(spec.data_type, "enum")
        self.assertEqual(spec.source_page, 6)
        self._assert_missing(DRIVE_TYPE_SPEC, EXPECTED_DRIVE_TYPE, 9338)
        plan = importer.plan_import(ROOT, spec)
        self.assertEqual({row["value"] for row in plan.missing_rows}, {"4x2", "4x4"})

    def test_exact_5_lpg_petrol_fuel_type_values_use_the_existing_mapping(self) -> None:
        spec = importer.load_spec(FUEL_TYPE_SPEC)
        self.assertEqual(spec.attribute_code, "fuel_type")
        self.assertEqual(spec.data_type, "enum")
        self.assertEqual(spec.source_page, 6)
        self._assert_missing(FUEL_TYPE_SPEC, EXPECTED_FUEL_TYPE, 9349)
        plan = importer.plan_import(ROOT, spec)
        self.assertEqual({row["value"] for row in plan.missing_rows}, {"lpg_petrol"})

    def test_review_receipts_bind_exact_pages_and_candidate_fragments(self) -> None:
        page4 = json.loads(PAGE4_EVIDENCE.read_text(encoding="utf-8"))
        page6_drive = json.loads(PAGE6_DRIVE_EVIDENCE.read_text(encoding="utf-8"))
        page6_fuel = json.loads(PAGE6_FUEL_EVIDENCE.read_text(encoding="utf-8"))
        for evidence in (page4, page6_drive, page6_fuel):
            self.assertEqual(evidence["source_code"], "src_pl_striker_price_my26_20261102")
            self.assertEqual(evidence["source_sha256"], "d9e1e874ceaf2b65faf37650ad7be4b9a7c9710ee1d09cbdee5856c286e62d35")
            self.assertEqual(evidence["origin_artifact_sha256"], "058dd3f3708ab4f887d4f0d0997837dae3952fbc6e093db147482fb448b09a5c")
            self.assertEqual(evidence["provenance_receipt_sha256"], "da4a63f7c6a7d309bb78fc828825df508c3132d401bc065e9434a473d639cdc6")
            self.assertEqual(evidence["candidate_origin"], "ollama_semantic_extraction")

        self.assertEqual(page4["pages"][0]["page"], 4)
        self.assertEqual(page4["pages"][0]["page_text_size_bytes"], 12082)
        self.assertEqual(
            page4["pages"][0]["page_text_sha256"],
            "76543ad7434105bd654ffd58e76bbd7316d3e40a633fb683ae8cb614dfae3e8c",
        )
        self.assertEqual(
            page4["candidate_ids"],
            [
                "ollama_e7fffbd8471e1e552940f945",
                "ollama_1a3ac8d171f12cdffce1e402",
                "ollama_ba10d6e30b1bec61c9f0f94a",
            ],
        )

        for evidence in (page6_drive, page6_fuel):
            self.assertEqual(evidence["pages"][0]["page"], 6)
            self.assertEqual(evidence["pages"][0]["page_text_size_bytes"], 6050)
            self.assertEqual(
                evidence["pages"][0]["page_text_sha256"],
                "50993f2e10e3b6d7306d3f2afeaca13b1eb5fb27a16667ce05349ec6e42d3be9",
            )
        self.assertEqual(page6_drive["candidate_ids"], ["ollama_00964cc19db535c2a47e8f3c"])
        self.assertEqual(page6_fuel["candidate_ids"], ["ollama_3ea1629c88595d8216eb7080"])


if __name__ == "__main__":
    unittest.main()

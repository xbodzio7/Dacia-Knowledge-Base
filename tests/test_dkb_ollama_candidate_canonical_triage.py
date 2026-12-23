from __future__ import annotations

import csv
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from tools.dkb_ollama_candidate_canonical_triage import (
    CandidateTriageError,
    build_report,
    classify_candidate_domain,
    normalize_scalar_value,
)


class OllamaCandidateCanonicalTriageTests(unittest.TestCase):
    def fixture(self):
        temporary = tempfile.TemporaryDirectory()
        root = Path(temporary.name)
        master = root / "master"
        master.mkdir()
        source_intake = root / "source_intake"
        source_intake.mkdir()
        (source_intake / "attribute_label_aliases.csv").write_text(
            "source_code,field_label,attribute_code,status,rationale\n", encoding="utf-8"
        )
        schemas = {
            "sources.csv": (
                ["id", "code", "file_path", "sha256", "document_date", "market"],
                [{"id": "1", "code": "src_current", "file_path": "PDF/Cenniki/current.pdf",
                  "sha256": "a" * 64, "document_date": "2026-12-08", "market": "PL"}],
            ),
            "attributes.csv": (
                ["id", "code", "name", "category", "data_type", "unit", "status"],
                [{"id": "1", "code": "engine_power", "name": "Power", "category": "Engine",
                  "data_type": "integer", "unit": "kW", "status": "active"}],
            ),
            "configurations.csv": (
                ["id", "code", "status"],
                [{"id": "1", "code": "jogger_ecog120_manual", "status": "active"}],
            ),
            "source_configurations.csv": (
                ["id", "source_code", "configuration_code", "relationship"],
                [{"id": "1", "source_code": "src_current",
                  "configuration_code": "jogger_ecog120_manual", "relationship": "documents"}],
            ),
            "configuration_attribute_values.csv": (
                ["id", "configuration_code", "attribute_code", "source_code", "value"],
                [],
            ),
            "attribute_aliases.csv": (
                ["alias_code", "canonical_code", "status", "rationale"],
                [],
            ),
        }
        for name, (fields, rows) in schemas.items():
            with (master / name).open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
                writer.writeheader()
                writer.writerows(rows)
        page_text = "Moc maksymalna: 120 kW."
        manifest = {
            "kind": "dkb_existing_page_text_input_bundle",
            "source_code": "src_current",
            "source_sha256": "a" * 64,
            "source_path": "PDF/Cenniki/current.pdf",
            "document_date": "2026-12-08",
            "market": "PL",
            "page_count": 8,
            "pages": [f"page-{number:02d}.txt" for number in range(1, 9)],
            "origin_artifact_id": "123456",
            "artifact_sha256": "b" * 64,
            "extraction_reused": True,
            "pdf_reextracted": False,
        }
        candidate = {
            "kind": "dkb_ollama_semantic_candidates",
            "source": {"source_code": "src_current", "source_sha256": "a" * 64, "page": 3},
            "input_text_sha256": hashlib.sha256(page_text.encode()).hexdigest(),
            "candidate_count": 1,
            "safety": {
                "candidate_only": True,
                "source_quotes_verified_exactly": True,
                "values_verified_within_quotes": True,
                "master_data_mutated": False,
            },
            "candidates": [{
                "candidate_id": "ollama_test",
                "field_label": "Power",
                "value": "120",
                "source_quote": "Moc maksymalna: 120 kW.",
                "candidate_kind": "technical_specification",
            }],
            "input_bundle": {
                "origin_artifact_id": "123456",
                "artifact_sha256": "b" * 64,
                "extraction_reused": True,
                "pdf_reextracted": False,
            },
        }
        return temporary, master, candidate, manifest, page_text

    def test_exact_mapping_is_review_only_and_never_importable(self):
        temporary, master, candidate, manifest, page_text = self.fixture()
        self.addCleanup(temporary.cleanup)
        report = build_report(candidate, manifest, page_text, master)
        self.assertEqual(report["decisions"][0]["status"], "mapped_needs_human_review")
        self.assertEqual(report["decisions"][0]["attribute_code"], "engine_power")
        self.assertEqual(report["summary"]["importable_count"], 0)
        self.assertFalse(report["safety"]["import_plan_created"])
        self.assertFalse(report["safety"]["master_data_mutated"])
        self.assertEqual(
            report["input_bundle"]["artifact_provenance"],
            "declared_only_not_independently_verified",
        )
        receipt = {
            "schema_version": 1,
            "kind": "dkb_verified_source_text_artifact_receipt",
            "repository": "xbodzio7/Dacia-Knowledge-Base",
            "origin_workflow_run_id": 123,
            "origin_workflow_run_sha": "c" * 40,
            "origin_artifact_id": 123456,
            "origin_artifact_name": "fixture-source-text-audit",
            "origin_artifact_digest": "sha256:" + "b" * 64,
            "origin_archive_size_bytes": 1000,
            "source_code": manifest["source_code"],
            "source_sha256": manifest["source_sha256"],
            "source_path": manifest["source_path"],
            "document_date": manifest["document_date"],
            "market": manifest["market"],
            "page_count": manifest["page_count"],
            "page_text_files": [
                {"file": f"page-{number:02d}.txt", "size_bytes": 1, "sha256": "d" * 64}
                for number in range(1, manifest["page_count"] + 1)
            ],
            "verified_at_utc": "2026-12-21T00:00:00+00:00",
            "verification": {
                "origin_run_completed_successfully": True,
                "origin_run_on_main": True,
                "artifact_belongs_to_exact_run": True,
                "downloaded_zip_matches_github_api_sha256": True,
                "zip_paths_safe_and_unique": True,
                "capture_manifest_matches_registered_source": True,
                "all_retained_page_text_files_present_and_hashed": True,
            },
        }
        receipt["page_text_files"][2] = {
            "file": "page-03.txt",
            "size_bytes": len(page_text.encode("utf-8")),
            "sha256": hashlib.sha256(page_text.encode("utf-8")).hexdigest(),
        }
        canonical = json.dumps(receipt, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
        receipt["receipt_sha256"] = hashlib.sha256(canonical).hexdigest()
        verified = build_report(candidate, manifest, page_text, master, receipt)
        self.assertEqual(
            verified["input_bundle"]["artifact_provenance"],
            "github_api_archive_digest_and_page_text_verified",
        )
        self.assertEqual(verified["input_bundle"]["provenance_receipt_sha256"], receipt["receipt_sha256"])
        self.assertTrue(verified["safety"]["artifact_provenance_verified"])
        self.assertEqual(verified["summary"]["importable_count"], 0)
        long_quote = "Cena katalogowa 92 900 zł. " + ("Opis modelu i wyposażenia. " * 12) + "Już od 1 290 zł miesięcznie w Najmie."
        self.assertEqual(classify_candidate_domain({"candidate_kind": "price", "field_label": "price", "value": "92 900 zł", "source_quote": long_quote}), "catalogue_pricing")
        self.assertEqual(classify_candidate_domain({"candidate_kind": "price", "field_label": "price", "value": "1 290 zł", "source_quote": long_quote}), "leasing_finance")
        self.assertEqual(classify_candidate_domain({"candidate_kind": "price", "field_label": "Miesięczna rata brutto", "value": "14,87%", "source_quote": "Miesięczna rata brutto 14,87%; opłata wstępna 14,87%"}), "leasing_finance")
        self.assertEqual(classify_candidate_domain({"candidate_kind": "technical_specification", "field_label": "okres ochrony", "value": "7 lat", "source_quote": "Najem 36 miesięcy; gwarancja i okres ochrony 7 lat"}), "warranty")
        self.assertEqual(classify_candidate_domain({"candidate_kind": "technical_specification", "field_label": "czas promocji", "value": "36 miesięcy", "source_quote": "Najem i gwarancja; czas promocji 36 miesięcy"}), "promotion")
        self.assertEqual(classify_candidate_domain({"candidate_kind": "availability", "field_label": "availability", "value": "Dacia Striker dla Ciebie", "source_quote": "Dacia Striker dla Ciebie"}), "commercial_availability")
        self.assertEqual(normalize_scalar_value("1 199-", "integer"), normalize_scalar_value("1199", "integer"))
        self.assertEqual(normalize_scalar_value("0,839", "decimal"), normalize_scalar_value("0.839", "decimal"))

        # Resolve a registered legacy code to its canonical code and detect the existing fact.
        with (master / "attributes.csv").open("a", encoding="utf-8") as handle:
            handle.write("2,drive_layout,Legacy drive layout,Drivetrain,enum,,active\n3,drive_type,Drive type,Drivetrain,enum,,active\n4,engine_displacement,Displacement,Engine,integer,cm3,active\n")
        with (master / "attribute_aliases.csv").open("a", encoding="utf-8") as handle:
            handle.write("drive_layout,drive_type,read_legacy_only,Verified legacy alias\n")
        with (master / "configuration_attribute_values.csv").open("a", encoding="utf-8") as handle:
            handle.write("9,jogger_ecog120_manual,drive_layout,src_current,4x4\n")
        alias_candidate = json.loads(json.dumps(candidate))
        alias_text = "Napęd: 4x4."
        alias_candidate["input_text_sha256"] = hashlib.sha256(alias_text.encode()).hexdigest()
        alias_candidate["candidates"][0].update({"field_label": "DRIVE_LAYOUT", "value": "4x4", "source_quote": alias_text})
        alias_decision = build_report(alias_candidate, manifest, alias_text, master)["decisions"][0]
        self.assertEqual(alias_decision["attribute_code"], "drive_type")
        self.assertEqual(alias_decision["status"], "already_present")
        self.assertEqual(alias_decision["attribute_alias_resolution"]["matched_legacy_code"], "drive_layout")

        # Exact source-scoped Polish display label maps to one active canonical attribute.
        label_alias_path = master.parent / "source_intake" / "attribute_label_aliases.csv"
        with label_alias_path.open("a", encoding="utf-8") as handle:
            handle.write("src_current,pojemność skokowa,engine_displacement,verified,Exact Striker technical-table label\n")
        with (master / "configuration_attribute_values.csv").open("a", encoding="utf-8") as handle:
            handle.write("10,jogger_ecog120_manual,engine_displacement,src_current,1199\n")
        polish_candidate = json.loads(json.dumps(candidate))
        polish_text = "Pojemność skokowa: 1 199 cm3."
        polish_candidate["input_text_sha256"] = hashlib.sha256(polish_text.encode()).hexdigest()
        polish_candidate["candidates"][0].update({
            "field_label": "POJEMNOŚĆ SKOKOWA", "value": "1 199", "source_quote": polish_text,
        })
        polish_decision = build_report(polish_candidate, manifest, polish_text, master)["decisions"][0]
        self.assertEqual(polish_decision["attribute_code"], "engine_displacement")
        self.assertEqual(polish_decision["status"], "already_present")
        self.assertEqual(polish_decision["attribute_label_alias_resolution"]["canonical_code"], "engine_displacement")
        provenance_source = (Path(__file__).resolve().parents[1] / "tools/dkb_ae_artifact_provenance.py").read_text(encoding="utf-8")
        self.assertIn("verified_input_bundle_receipts", provenance_source)
        self.assertIn("provenance receipt must be read from the canonical repository receipt directory", provenance_source)
        repository_receipt_path = (
            Path(__file__).resolve().parents[1]
            / "data/source_intake/verified_input_bundle_receipts/striker_my26_20261102_artifact_14963738199.json"
        )
        repository_receipt = json.loads(repository_receipt_path.read_text(encoding="utf-8"))
        repository_receipt_hash = repository_receipt.pop("receipt_sha256")
        canonical_repository_receipt = json.dumps(
            repository_receipt, ensure_ascii=False, sort_keys=True, separators=(",", ":")
        ).encode("utf-8")
        self.assertEqual(hashlib.sha256(canonical_repository_receipt).hexdigest(), repository_receipt_hash)
        self.assertEqual(repository_receipt["origin_artifact_id"], 14963738199)
        self.assertEqual(repository_receipt["page_count"], 8)
        self.assertEqual(repository_receipt["page_text_files"][6]["size_bytes"], 1)

        mismatched_page_receipt = json.loads(json.dumps(receipt))
        mismatched_page_receipt["page_text_files"][2]["sha256"] = "0" * 64
        canonical = json.dumps(
            {key: value for key, value in mismatched_page_receipt.items() if key != "receipt_sha256"},
            ensure_ascii=False, sort_keys=True, separators=(",", ":"),
        ).encode("utf-8")
        mismatched_page_receipt["receipt_sha256"] = hashlib.sha256(canonical).hexdigest()
        with self.assertRaisesRegex(CandidateTriageError, "page-03.txt hash does not match trusted source-artifact receipt"):
            build_report(candidate, manifest, page_text, master, mismatched_page_receipt)

    def test_multi_configuration_source_is_not_guessed(self):
        temporary, master, candidate, manifest, page_text = self.fixture()
        self.addCleanup(temporary.cleanup)
        path = master / "source_configurations.csv"
        with path.open("a", encoding="utf-8") as handle:
            handle.write("2,src_current,jogger_ecog120_automatic,documents\n")
        with (master / "configurations.csv").open("a", encoding="utf-8") as handle:
            handle.write("2,jogger_ecog120_automatic,active\n")
        report = build_report(candidate, manifest, page_text, master)
        self.assertEqual(report["decisions"][0]["status"], "needs_configuration_review")
        self.assertEqual(report["summary"]["importable_count"], 0)
        values_path = master / "configuration_attribute_values.csv"
        with values_path.open("a", encoding="utf-8") as handle:
            handle.write("9,jogger_ecog120_manual,engine_power,src_current,120\n10,jogger_ecog120_automatic,engine_power,src_current,120\n")
        report = build_report(candidate, manifest, page_text, master)
        self.assertEqual(report["decisions"][0]["status"], "already_present")
        values_path.write_text("id,configuration_code,attribute_code,source_code,value\n9,jogger_ecog120_manual,engine_power,src_current,120\n", encoding="utf-8")
        report = build_report(candidate, manifest, page_text, master)
        self.assertEqual(report["decisions"][0]["status"], "partially_present_multi_configuration")
        values_path.write_text("id,configuration_code,attribute_code,source_code,value\n9,jogger_ecog120_manual,engine_power,src_current,120\n10,jogger_ecog120_automatic,engine_power,src_current,119\n11,jogger_ecog120_automatic,engine_power,src_current,118\n", encoding="utf-8")
        report = build_report(candidate, manifest, page_text, master)
        self.assertEqual(report["decisions"][0]["status"], "partially_present_multi_configuration")
        self.assertNotIn("conflicting_configurations", report["decisions"][0])
        self.assertEqual(report["decisions"][0]["existing_values_by_configuration"]["jogger_ecog120_automatic"], ["118", "119"])
        values_path.write_text("id,configuration_code,attribute_code,source_code,value\\n9,jogger_ecog120_manual,engine_power,src_current,119\\n10,jogger_ecog120_automatic,engine_power,src_current,118\\n11,jogger_ecog120_automatic,engine_power,src_current,117\\n", encoding="utf-8")
        report = build_report(candidate, manifest, page_text, master)
        self.assertEqual(report["decisions"][0]["status"], "needs_configuration_review")
        self.assertNotIn("conflicting_configurations", report["decisions"][0])

    def test_existing_master_value_is_detected(self):
        temporary, master, candidate, manifest, page_text = self.fixture()
        self.addCleanup(temporary.cleanup)
        with (master / "configuration_attribute_values.csv").open("a", encoding="utf-8") as handle:
            handle.write("9,jogger_ecog120_manual,engine_power,src_current,120\n")
        report = build_report(candidate, manifest, page_text, master)
        self.assertEqual(report["decisions"][0]["status"], "already_present")

    def test_quote_and_page_text_hash_are_revalidated(self):
        temporary, master, candidate, manifest, page_text = self.fixture()
        self.addCleanup(temporary.cleanup)
        candidate["candidates"][0]["source_quote"] = "quote absent from retained text"
        with self.assertRaisesRegex(CandidateTriageError, "quote is not in retained page text"):
            build_report(candidate, manifest, page_text, master)

    def test_source_registry_mismatch_blocks_triage(self):
        temporary, master, candidate, manifest, page_text = self.fixture()
        self.addCleanup(temporary.cleanup)
        manifest["source_path"] = "PDF/Cenniki/other.pdf"
        with self.assertRaisesRegex(CandidateTriageError, "does not match registered master source"):
            build_report(candidate, manifest, page_text, master)


if __name__ == "__main__":
    unittest.main()

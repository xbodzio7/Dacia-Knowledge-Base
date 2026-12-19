from __future__ import annotations

import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import import_configuration_attribute_availability as importer


class ConfigurationAvailabilityImporterTests(unittest.TestCase):
    def _fixture(self, root: Path) -> Path:
        (root / "data/master/enums").mkdir(parents=True)
        (root / "data/imports").mkdir(parents=True)
        def write(path: str, header: list[str], rows: list[dict[str, str]]) -> None:
            target = root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=header, lineterminator="\n")
                writer.writeheader()
                writer.writerows(rows)
        write("data/master/configuration_attribute_availability.csv", list(importer.FIELDS), [])
        write("data/master/configurations.csv", ["id","code","status"], [
            {"id":"1","code":"cfg_a","status":"active"}])
        write("data/master/attributes.csv", ["id","code","status"], [
            {"id":"1","code":"heated_front_seats","status":"active"}])
        write("data/master/enums/equipment_availability_statuses.csv",
              ["code","name","description","status"], [
                  {"code":"standard","name":"Standard","description":"","status":"active"},
                  {"code":"optional","name":"Optional","description":"","status":"active"},
                  {"code":"not_available","name":"Not available","description":"","status":"active"},
                  {"code":"unknown","name":"Unknown","description":"","status":"active"},
                  {"code":"package","name":"Package","description":"","status":"active"}])
        write("data/master/source_configurations.csv",
              ["id","source_code","configuration_code","relationship","notes"], [
                  {"id":"1","source_code":"SRC","configuration_code":"cfg_a","relationship":"documents","notes":""}])
        write("data/master/sources.csv",
              ["id","code","source_type","title","publisher","market","document_date","external_reference","file_path","sha256","status","notes"], [
                  {"id":"1","code":"SRC","source_type":"configuration_pdf","title":"Cennik","publisher":"Dacia","market":"PL","document_date":"2026-12-01","external_reference":"","file_path":"sources/source.pdf","sha256":"0"*64,"status":"active","notes":""}])
        (root / "sources").mkdir(exist_ok=True)
        (root / "sources/source.pdf").write_bytes(b"sample pdf")
        (root / "data/source_intake").mkdir(parents=True)
        (root / "data/source_intake/official_cennik_source_priority_20261215.json").write_text(
            json.dumps({"current_sources":[{"source_code":"SRC","document_date":"2026-12-01",
                "repository_path":"sources/source.pdf","sha256":"0"*64,"temporal_role":"current"}]}),
            encoding="utf-8")
        package = root / "project/packages/demo"
        package.mkdir(parents=True)
        spec = package / "availability.json"
        spec.write_text(json.dumps({
            "version":1,"kind":"configuration_attribute_availability","id_start":1,
            "observation_date":"2026-12-02","source_page":3,"source_section":"Wyposażenie",
            "notes_template":"Page {page}; {source_text}",
            "rows":[{"configuration_code":"cfg_a","attribute_code":"heated_front_seats",
                "availability_status":"optional","source_code":"SRC","source_text":"Fotele podgrzewane"}]
        }),encoding="utf-8")
        return spec

    def test_load_spec_accepts_only_canonical_status(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            spec_path = self._fixture(Path(temporary))
            spec = importer.load_spec(spec_path)
            self.assertEqual(len(spec.rows), 1)
            self.assertEqual(spec.rows[0].availability_status, "optional")
            payload = json.loads(spec_path.read_text(encoding="utf-8"))
            payload["rows"][0]["availability_status"] = "not_applicable"
            spec_path.write_text(json.dumps(payload), encoding="utf-8")
            with self.assertRaisesRegex(importer.ImportSpecError, "approved canonical status"):
                importer.load_spec(spec_path)

    def test_plan_and_apply_append_exact_source_backed_row(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            spec = importer.load_spec(self._fixture(root))
            with patch.object(importer, "_verify_source_evidence"):
                plan = importer.plan_import(root, spec)
                self.assertEqual(len(plan.missing_rows), 1)
                result = importer.apply_import(root, spec)
                self.assertEqual(len(result.missing_rows), 0)
                self.assertEqual(len(result.existing_rows), 1)
                repeated = importer.apply_import(root, spec)
                self.assertEqual(len(repeated.missing_rows), 0)
                self.assertEqual(len(importer.read_csv(root / importer.MASTER_RELATIVE)[1]), 1)

    def test_source_configuration_link_is_mandatory(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            spec = importer.load_spec(self._fixture(root))
            links = root / "data/master/source_configurations.csv"
            links.write_text("id,source_code,configuration_code,relationship,notes\n", encoding="utf-8")
            with patch.object(importer, "_verify_source_evidence"):
                with self.assertRaisesRegex(importer.ImportSpecError, "source does not document"):
                    importer.plan_import(root, spec)

    def test_current_source_registry_identity_is_enforced(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            spec = importer.load_spec(self._fixture(root))
            with patch.object(importer, "read_csv", wraps=importer.read_csv) as read:
                with patch.object(importer, "_registered_source_path", return_value=root / "sources/source.pdf"), \
                     patch.object(importer, "_file_sha256", return_value="0"*64), \
                     patch.object(importer, "extract_page_candidates", return_value=[("fixture","Wyposażenie Fotele podgrzewane")]):
                    importer._verify_source_evidence(root, spec)
            self.assertGreaterEqual(read.call_count, 1)


if __name__ == "__main__":
    unittest.main()

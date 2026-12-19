from __future__ import annotations

import csv
import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = ROOT / "data/source_intake/official_cennik_source_priority_20261215.json"
SOURCES_PATH = ROOT / "data/master/sources.csv"


class OfficialCennikSourcePriorityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        with SOURCES_PATH.open("r", encoding="utf-8-sig", newline="") as handle:
            cls.sources = {row["code"]: row for row in csv.DictReader(handle)}

    def test_exactly_one_current_source_per_model_family(self) -> None:
        current = self.manifest["current_sources"]
        models = [item["model"] for item in current]
        self.assertEqual(len(current), 6)
        self.assertEqual(len(models), len(set(models)))
        self.assertEqual(
            {item["model"] for item in current},
            {"Sandero / Sandero Stepway", "Duster", "Jogger", "Bigster", "Spring", "Striker"},
        )

    def test_current_sources_match_registry_and_archived_files(self) -> None:
        for item in self.manifest["current_sources"]:
            with self.subTest(source_code=item["source_code"]):
                row = self.sources[item["source_code"]]
                self.assertEqual(row["market"], item["market"])
                self.assertEqual(row["document_date"], item["document_date"])
                self.assertEqual(row["file_path"], item["repository_path"])
                self.assertEqual(row["sha256"], item["sha256"])
                self.assertEqual(row["status"], "active")
                path = (ROOT / item["repository_path"]).resolve()
                self.assertTrue(path.is_relative_to(ROOT.resolve()))
                self.assertTrue(path.is_file())
                self.assertRegex(item["sha256"], r"^[0-9a-f]{64}$")
                self.assertEqual(item["temporal_role"], "current")

    def test_historical_sources_are_explicit_and_non_blocking(self) -> None:
        current_codes = {item["source_code"] for item in self.manifest["current_sources"]}
        historical = self.manifest["historical_sources"]
        historical_codes = [item["source_code"] for item in historical]
        self.assertEqual(len(historical_codes), len(set(historical_codes)))
        self.assertFalse(current_codes & set(historical_codes))
        for item in historical:
            with self.subTest(source_code=item["source_code"]):
                self.assertIn(item["source_code"], self.sources)
                self.assertEqual(item["temporal_role"], "historical")
                self.assertTrue(item["non_blocking"])
                self.assertTrue(item["superseded_by"])

    def test_duster_october_hash_gap_is_historical_not_a_current_blocker(self) -> None:
        historical = {
            item["source_code"]: item
            for item in self.manifest["historical_sources"]
        }
        code = "src_pl_duster_price_my26_20261001"
        self.assertIn(code, historical)
        self.assertEqual(self.sources[code]["sha256"], "")
        self.assertIn(
            "non-blocking",
            historical[code]["reason"].lower(),
        )
        current_duster = next(
            item for item in self.manifest["current_sources"]
            if item["model"] == "Duster"
        )
        self.assertEqual(current_duster["document_date"], "2026-11-02")
        self.assertTrue(current_duster["sha256"])
        stale_links = self.manifest["official_page_link_observations"]
        duster_link = next(item for item in stale_links if item["model"] == "Duster")
        self.assertEqual(duster_link["disposition"], "stale_official_page_download_link_non_blocking")
        self.assertLess(duster_link["download_pdf_effective_date"], current_duster["document_date"])
        self.assertEqual(duster_link["retained_current_source_code"], current_duster["source_code"])

    def test_registry_active_status_is_not_temporal_role(self) -> None:
        policy = self.manifest["policy"]
        self.assertIn("record-lifecycle", policy["source_registry_status_semantics"])
        self.assertIn("Temporal roles are defined here", policy["source_registry_status_semantics"])


if __name__ == "__main__":
    unittest.main()

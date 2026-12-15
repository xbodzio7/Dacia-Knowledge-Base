from __future__ import annotations

import hashlib
import json
import tempfile
import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from official_cennik_current_source_preflight import validate


class OfficialCennikCurrentSourcePreflightTests(unittest.TestCase):
    def _fixture(self, root: Path) -> tuple[dict, list[dict], list[dict]]:
        (root / "data/source_intake").mkdir(parents=True)
        (root / "data/master").mkdir(parents=True)
        (root / "sources").mkdir()
        current = []
        sources = []
        links = []
        configurations = []
        for index, model in enumerate(("Sandero / Sandero Stepway", "Duster", "Jogger", "Bigster", "Spring", "Striker")):
            code = f"current_{index}"
            relative = f"sources/{code}.pdf"
            payload = f"pdf-bytes-{index}".encode()
            (root / relative).write_bytes(payload)
            digest = hashlib.sha256(payload).hexdigest()
            current.append({
                "model": model, "source_code": code, "market": "PL",
                "document_date": "2026-11-02", "repository_path": relative,
                "sha256": digest, "temporal_role": "current",
            })
            sources.append({
                "code": code, "market": "PL", "document_date": "2026-11-02",
                "file_path": relative, "sha256": digest, "status": "active",
            })
            config = f"configuration_{index}"
            configurations.append({"code": config})
            links.append({"source_code": code, "configuration_code": config})
        historical_code = "historical_old"
        historical_payload = b"old"
        (root / "sources/historical.pdf").write_bytes(historical_payload)
        sources.append({
            "code": historical_code, "market": "PL", "document_date": "2026-01-01",
            "file_path": "sources/historical.pdf", "sha256": hashlib.sha256(historical_payload).hexdigest(),
            "status": "active",
        })
        manifest = {
            "current_sources": current,
            "historical_sources": [{
                "source_code": historical_code, "temporal_role": "historical",
                "non_blocking": True, "superseded_by": current[0]["source_code"],
            }],
        }
        (root / "data/source_intake/official_cennik_source_priority_20261215.json").write_text(
            json.dumps(manifest), encoding="utf-8"
        )
        for path, rows in (
            ("data/master/sources.csv", sources),
            ("data/master/source_configurations.csv", links),
            ("data/master/configurations.csv", configurations),
        ):
            header = list(rows[0])
            (root / path).write_text(
                ",".join(header) + "\n" + "\n".join(",".join(row.get(key, "") for key in header) for row in rows) + "\n",
                encoding="utf-8",
            )
        return manifest, sources, links

    def test_valid_current_and_historical_sources_pass(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self._fixture(root)
            result = validate(root)
            self.assertEqual(result["status"], "pass")
            self.assertEqual(result["current_source_count"], 6)
            self.assertEqual(result["historical_source_count"], 1)

    def test_archived_byte_hash_mismatch_fails(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            manifest, _, _ = self._fixture(root)
            (root / manifest["current_sources"][0]["repository_path"]).write_bytes(b"changed")
            result = validate(root)
            self.assertEqual(result["status"], "fail")
            self.assertTrue(any("SHA-256 mismatch" in error for error in result["errors"]))

    def test_missing_configuration_link_fails(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            manifest, sources, links = self._fixture(root)
            links = [row for row in links if row["source_code"] != manifest["current_sources"][0]["source_code"]]
            header = "source_code,configuration_code"
            (root / "data/master/source_configurations.csv").write_text(
                header + "\n" + "\n".join(f"{row['source_code']},{row['configuration_code']}" for row in links) + "\n",
                encoding="utf-8",
            )
            result = validate(root)
            self.assertEqual(result["status"], "fail")
            self.assertTrue(any("no source-to-configuration links" in error for error in result["errors"]))


if __name__ == "__main__":
    unittest.main()

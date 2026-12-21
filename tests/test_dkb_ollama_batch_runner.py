from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools.dkb_ollama_batch_runner import (
    BatchError,
    parse_pages,
    run_batch,
    validate_manifest,
)

SOURCE_CODE = "src_pl_striker_price_my26_20261102"
SOURCE_SHA = "d9e1e874ceaf2b65faf37650ad7be4b9a7c9710ee1d09cbdee5856c286e62d35"

REGISTRY = {
    "kind": "official_polish_cennik_temporal_priority",
    "current_sources": [{
        "model": "Striker",
        "model_year": "MY26",
        "market": "PL",
        "source_code": SOURCE_CODE,
        "document_date": "2026-11-02",
        "repository_path": "PDF/Cenniki/striker-price.pdf",
        "sha256": SOURCE_SHA,
        "temporal_role": "current",
    }],
}

MANIFEST = {
    "kind": "dkb_existing_page_text_input_bundle",
    "source_code": SOURCE_CODE,
    "source_sha256": SOURCE_SHA,
    "source_path": "PDF/Cenniki/striker-price.pdf",
    "document_date": "2026-11-02",
    "market": "PL",
    "page_count": 3,
    "pages": ["page-01.txt", "page-02.txt", "page-03.txt"],
    "origin_artifact_id": "14963738199",
    "artifact_sha256": "058dd3f3708ab4f887d4f0d0997837dae3952fbc6e093db147482fb448b09a5c",
    "extraction_reused": True,
    "pdf_reextracted": False,
}


class StubClient:
    model = "qwen2.5:7b-instruct"

    def __init__(self) -> None:
        self.calls = 0

    def generate(self, _prompt: str) -> str:
        self.calls += 1
        return json.dumps({
            "candidates": [{
                "field_label": "Typ napędu",
                "value": "4x2",
                "source_quote": "Napęd: 4x2.",
                "candidate_kind": "technical_specification",
            }],
            "unresolved": [],
        })


class OllamaBatchRunnerTests(unittest.TestCase):
    def test_manifest_must_match_canonical_current_source(self) -> None:
        source = validate_manifest(MANIFEST, REGISTRY)
        self.assertEqual(source["source_code"], SOURCE_CODE)
        invalid = dict(MANIFEST, source_sha256="0" * 64)
        with self.assertRaisesRegex(BatchError, "does not match canonical registry"):
            validate_manifest(invalid, REGISTRY)
        workflow = (Path(__file__).resolve().parents[1] / ".github/workflows/verify-ollama-input-bundle.yml").read_text(encoding="utf-8")
        self.assertIn("github.rest.actions.getWorkflowRun", workflow)
        self.assertIn("github.rest.actions.getArtifact", workflow)
        self.assertIn("artifact.workflow_run?.id !== runId", workflow)
        self.assertIn("artifact.digest", workflow)
        self.assertIn("Downloaded ZIP digest mismatch", workflow)
        self.assertIn("path.is_absolute() or \"..\" in path.parts", workflow)
        self.assertIn("page_text_files", workflow)
        self.assertLess(workflow.index("if actual_digest != expected_digest"), workflow.index("with zipfile.ZipFile(archive)"))
        self.assertIn("permissions:\\n  actions: read\\n  contents: read", workflow)

    def test_historical_source_is_rejected(self) -> None:
        historical = json.loads(json.dumps(REGISTRY))
        historical["current_sources"][0]["temporal_role"] = "historical"
        with self.assertRaisesRegex(BatchError, "only a current Polish MY26"):
            validate_manifest(MANIFEST, historical)

    def test_pages_must_be_explicit_unique_and_in_range(self) -> None:
        self.assertEqual(parse_pages("1,3", 3, MANIFEST["pages"]), [1, 3])
        with self.assertRaises(BatchError):
            parse_pages("1,1", 3, MANIFEST["pages"])
        with self.assertRaises(BatchError):
            parse_pages("4", 3, MANIFEST["pages"])
        with self.assertRaises(BatchError):
            parse_pages("", 3, MANIFEST["pages"])

    def test_batch_skips_empty_page_and_reuses_identical_output(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            manifest_path = root / "manifest.json"
            manifest_path.write_text(json.dumps(MANIFEST), encoding="utf-8")
            text_dir = root / "page-text"
            text_dir.mkdir()
            (text_dir / "page-01.txt").write_text("Napęd: 4x2.", encoding="utf-8")
            (text_dir / "page-02.txt").write_text("   \n", encoding="utf-8")
            output_dir = root / "candidates"
            client = StubClient()

            first = run_batch(
                manifest_path=manifest_path,
                page_text_dir=text_dir,
                output_dir=output_dir,
                pages=[1, 2],
                registry=REGISTRY,
                client=client,
            )
            self.assertEqual(first["created"], ["page-01.candidates.json"])
            self.assertEqual(first["skipped_empty_pages"], [2])
            self.assertEqual(client.calls, 1)
            saved = json.loads((output_dir / "page-01.candidates.json").read_text(encoding="utf-8"))
            self.assertTrue(saved["safety"]["candidate_only"])
            self.assertFalse(saved["safety"]["master_data_mutated"])

            second = run_batch(
                manifest_path=manifest_path,
                page_text_dir=text_dir,
                output_dir=output_dir,
                pages=[1, 2],
                registry=REGISTRY,
                client=client,
            )
            self.assertEqual(second["reused"], ["page-01.candidates.json"])
            self.assertEqual(client.calls, 1)

    def test_existing_output_with_different_input_is_not_overwritten(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            manifest_path = root / "manifest.json"
            manifest_path.write_text(json.dumps(MANIFEST), encoding="utf-8")
            text_dir = root / "page-text"
            text_dir.mkdir()
            (text_dir / "page-01.txt").write_text("Napęd: 4x2.", encoding="utf-8")
            output_dir = root / "candidates"
            output_dir.mkdir()
            (output_dir / "page-01.candidates.json").write_text("{}", encoding="utf-8")
            with self.assertRaisesRegex(BatchError, "conflicts with current source/page input"):
                run_batch(
                    manifest_path=manifest_path,
                    page_text_dir=text_dir,
                    output_dir=output_dir,
                    pages=[1],
                    registry=REGISTRY,
                    client=StubClient(),
                )
            self.assertEqual(
                (output_dir / "page-01.candidates.json").read_text(encoding="utf-8"),
                "{}",
            )


if __name__ == "__main__":
    unittest.main()

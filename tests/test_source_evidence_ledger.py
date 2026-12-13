from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from source_evidence_ledger import EvidenceLedgerError, validate_report  # noqa: E402


REPORT = ROOT / "data/reporting/sandero_brochure_gap_closure_20261212_001.json"


class SourceEvidenceLedgerTests(unittest.TestCase):
    def test_completed_sandero_report_has_exact_evidence_import_bijection(self) -> None:
        result = validate_report(ROOT, REPORT)
        self.assertEqual(result["report_id"], "sandero_brochure_gap_closure_20261212_001")
        self.assertEqual(result["accepted_evidence_records"], 12)
        self.assertEqual(result["imported_records"], 12)
        self.assertEqual(result["import_specs"], 5)

    def _mutated_report(self, mutate):
        payload = json.loads(REPORT.read_text(encoding="utf-8"))
        mutate(payload)
        temporary = tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            suffix=".json",
            delete=False,
        )
        with temporary:
            json.dump(payload, temporary, ensure_ascii=False)
        return Path(temporary.name)

    def test_rejects_an_accepted_fact_without_an_imported_row(self) -> None:
        path = self._mutated_report(lambda payload: payload["imported_records"].pop())
        try:
            with self.assertRaisesRegex(EvidenceLedgerError, "bijection failed"):
                validate_report(ROOT, path)
        finally:
            path.unlink(missing_ok=True)

    def test_rejects_evidence_value_that_disagrees_with_import_spec(self) -> None:
        def mutate(payload):
            payload["accepted_evidence_records"][0]["value"] = 999

        path = self._mutated_report(mutate)
        try:
            with self.assertRaisesRegex(EvidenceLedgerError, "value differs"):
                validate_report(ROOT, path)
        finally:
            path.unlink(missing_ok=True)

    def test_rejects_duplicate_evidence_identifiers(self) -> None:
        def mutate(payload):
            payload["accepted_evidence_records"][1]["evidence_id"] = (
                payload["accepted_evidence_records"][0]["evidence_id"]
            )

        path = self._mutated_report(mutate)
        try:
            with self.assertRaisesRegex(EvidenceLedgerError, "evidence_id"):
                validate_report(ROOT, path)
        finally:
            path.unlink(missing_ok=True)


if __name__ == "__main__":
    unittest.main()

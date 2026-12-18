"""Regression tests for the Jogger AFU/EBA emergency-brake-assist import."""

from __future__ import annotations

import unittest

from tools import import_jogger_emergency_brake_assist_20260809 as importer


class JoggerEmergencyBrakeAssistTests(unittest.TestCase):
    def test_all_22_retained_configurator_pages_prove_afu_and_aebs_are_distinct(self) -> None:
        spec = importer.load_spec()
        documents = importer.verify_ledger(spec)
        importer.verify_sources(spec, documents)
        importer.verify_attribute_and_aliases(spec)
        self.assertEqual(len(documents), 22)
        self.assertEqual(len(spec["source_documents"]), 22)

    def test_22_standard_records_are_exact_and_idempotent(self) -> None:
        spec = importer.load_spec()
        expected = importer.expected_rows(spec)
        missing, existing = importer.plan(expected)
        self.assertEqual(missing, [])
        self.assertEqual(len(existing), 22)
        importer.verify_package(spec, expected)


if __name__ == "__main__":
    unittest.main()

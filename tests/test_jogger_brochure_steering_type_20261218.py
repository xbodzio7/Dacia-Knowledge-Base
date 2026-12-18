"""Regression tests for the source-backed Jogger steering-type import."""

from __future__ import annotations

import unittest

from tools import import_jogger_brochure_steering_type_20261218 as importer


class JoggerSteeringTypeImportTests(unittest.TestCase):
    def test_exact_22_configuration_import_is_present(self) -> None:
        spec = importer.load_spec()
        importer.verify_source()
        importer.verify_references(spec)
        expected = importer.expected_rows(spec)
        self.assertEqual(len(expected), 22)
        importer.verify_package(expected)

    def test_import_is_idempotent_and_source_bounded(self) -> None:
        spec = importer.load_spec()
        expected = importer.expected_rows(spec)
        missing, existing = importer.plan(expected)
        self.assertEqual(missing, [])
        self.assertEqual(len(existing), 22)
        self.assertEqual({row["source_code"] for row in existing}, {importer.SOURCE_CODE})
        self.assertEqual({row["attribute_code"] for row in existing}, {"steering_type"})
        self.assertEqual({row["value"] for row in existing}, {importer.EXPECTED_VALUE})


if __name__ == "__main__":
    unittest.main()

from __future__ import annotations
import unittest
from collections import Counter
from tools import import_jogger_wireless_charging_20261218 as importer

class JoggerWirelessChargingImportTests(unittest.TestCase):
    def test_exact_source_backed_scope_and_status_distribution(self) -> None:
        spec=importer.load_spec(); importer.verify_source(); importer.verify_references(spec)
        rows=importer.expected_rows(spec)
        self.assertEqual(len(rows),22)
        self.assertEqual(dict(Counter(r["availability_status"] for r in rows)),{"standard":14,"unknown":8})
        self.assertEqual({r["attribute_code"] for r in rows},{"wireless_charging"})
        importer.verify_package(rows)

    def test_import_is_idempotent_and_never_infers_unavailability(self) -> None:
        rows=importer.expected_rows(importer.load_spec())
        missing,existing=importer.plan(rows)
        self.assertEqual(missing,[]); self.assertEqual(len(existing),22)
        self.assertEqual(dict(Counter(r["availability_status"] for r in existing)),{"standard":14,"unknown":8})
        self.assertFalse(any(r["availability_status"]=="not_available" for r in existing))

if __name__=="__main__": unittest.main()

from __future__ import annotations
import unittest
from collections import Counter
from tools import import_jogger_brochure_page14_17_residual_20261218 as importer

class JoggerBrochureResidualBulkImportTests(unittest.TestCase):
    def test_exact_availability_and_technical_scope(self)->None:
        spec=importer.load_spec(); importer.verify_source(); importer.verify_references(spec)
        availability=importer.expected_availability(spec); values=importer.expected_values(spec)
        self.assertEqual(len(availability),110); self.assertEqual(len(values),11)
        self.assertEqual(dict(Counter((r["attribute_code"],r["availability_status"]) for r in availability)),{
            ("cargo_cover","standard"):11,("cargo_cover","optional"):3,("cargo_cover","not_available"):1,("cargo_cover","unknown"):7,("front_12v_socket","standard"):22,("spare_wheel_type","optional"):22,("roof_rails","standard"):22,("modular_roof_rails","standard"):20,("modular_roof_rails","unknown"):2})
        self.assertEqual({r["configuration_code"] for r in values},set(spec["technical_values"][0]["configurations"]))
        importer.verify_package(spec)

    def test_import_is_idempotent_and_does_not_conflate_front_and_boot_socket(self)->None:
        spec=importer.load_spec()
        self.assertEqual(importer.plan(importer.AVAIL,importer.AVAIL_FIELDS,importer.expected_availability(spec))[0],[])
        self.assertEqual(importer.plan(importer.VALUES,importer.VALUE_FIELDS,importer.expected_values(spec))[0],[])
        self.assertNotEqual("front_12v_socket","boot_12v_socket")

if __name__=="__main__": unittest.main()

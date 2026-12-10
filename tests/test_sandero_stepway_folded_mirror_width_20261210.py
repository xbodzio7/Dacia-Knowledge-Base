from __future__ import annotations

import json
import shutil
import tempfile
import unittest
from pathlib import Path

from tools import import_sandero_stepway_folded_mirror_width_20261210 as importer

ROOT = Path(__file__).resolve().parents[1]


class StepwayFoldedMirrorWidthImportTests(unittest.TestCase):
    def make_temp_root(self) -> Path:
        temp = Path(tempfile.mkdtemp(prefix="stepway-folded-width-"))
        shutil.copytree(ROOT / "data" / "master", temp / "data" / "master")
        for relative in (importer.SNAPSHOT_PATH, importer.SPEC_PATH, importer.PAGE20_REPORT_PATH):
            target = temp / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / relative, target)
        return temp

    def test_semantic_snapshot_and_spec_are_exact(self) -> None:
        snapshot = json.loads((ROOT / importer.SNAPSHOT_PATH).read_text(encoding="utf-8"))
        self.assertEqual(snapshot["evidence"][0]["value"], "1853/2012 (złożone/rozłożone)")
        self.assertEqual(snapshot["evidence"][0]["interpretation"], {"1853":"mirrors folded","2012":"mirrors unfolded"})
        spec = json.loads((ROOT / importer.SPEC_PATH).read_text(encoding="utf-8"))
        self.assertEqual(spec["attribute_code"], "overall_width_with_mirrors_folded")
        self.assertEqual(len(spec["rows"]), 5)
        self.assertEqual({row["value"] for row in spec["rows"]}, {"1853"})
        self.assertEqual({row["source_code"] for row in spec["rows"]}, {"src_pl_sandero_stepway_brochure_20260202"})

    def test_preflight_requires_all_five_existing_unfolded_values(self) -> None:
        plan = importer.preflight(ROOT)
        self.assertEqual(set(plan["configurations"]), set(importer.CONFIGURATIONS))
        self.assertEqual(len(plan["spec"]["rows"]), 5)
        self.assertEqual(plan["snapshot"]["evidence"][0]["interpretation"]["1853"], "mirrors folded")

    def test_apply_registers_only_attribute_and_semantic_source(self) -> None:
        temp = self.make_temp_root()
        before_values = (temp / "data/master/configuration_attribute_values.csv").read_bytes()
        before_links = (temp / "data/master/source_configurations.csv").read_bytes()
        result = importer.apply(temp)
        self.assertTrue(result["already_applied"])
        self.assertEqual(result["attributes_added"], 0)
        self.assertEqual(result["sources_added"], 0)
        self.assertEqual(importer.verify(temp)["configurations"], 5)
        self.assertEqual((temp / "data/master/configuration_attribute_values.csv").read_bytes(), before_values)
        self.assertEqual((temp / "data/master/source_configurations.csv").read_bytes(), before_links)

    def test_apply_is_idempotent_and_does_not_expand_configuration_scope(self) -> None:
        temp = self.make_temp_root()
        importer.apply(temp)
        attr_rows = (temp / "data/master/attributes.csv").read_text(encoding="utf-8").count("overall_width_with_mirrors_folded")
        source_rows = (temp / "data/master/sources.csv").read_text(encoding="utf-8").count(importer.WEB_SOURCE)
        second = importer.apply(temp)
        self.assertTrue(second["already_applied"])
        self.assertEqual((temp / "data/master/attributes.csv").read_text(encoding="utf-8").count("overall_width_with_mirrors_folded"), attr_rows)
        self.assertEqual((temp / "data/master/sources.csv").read_text(encoding="utf-8").count(importer.WEB_SOURCE), source_rows)


if __name__ == "__main__":
    unittest.main()

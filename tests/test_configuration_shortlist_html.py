from __future__ import annotations

import csv
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

REPOSITORY = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPOSITORY / "tools"))
sys.path.insert(0, str(REPOSITORY / "tests"))

import configuration_shortlist as cli  # noqa: E402
import offer_page  # noqa: E402
import test_configuration_shortlist as shortlist_fixture  # noqa: E402
from reporting import configuration_shortlist_html as html_report  # noqa: E402
from reporting.configuration_shortlist import (  # noqa: E402
    ShortlistCriteria,
    collect_report,
)
from reporting.configuration_shortlist_html import (  # noqa: E402
    collect_browser_catalog,
    render_html,
)


class ConfigurationShortlistHtmlTests(unittest.TestCase):
    def fixture(self, root: Path) -> Path:
        helper = shortlist_fixture.ConfigurationShortlistTests()
        repository = helper.fixture(root)
        helper.write_csv(
            repository / "data" / "master" / "attributes.csv",
            (
                "id",
                "code",
                "category",
                "name",
                "data_type",
                "unit",
                "description",
                "status",
            ),
            [
                (1, "heated_steering_wheel", "Comfort", "Heated steering wheel", "boolean", "", "", "active"),
                (2, "navigation_system", "Infotainment", "Navigation system", "boolean", "", "", "active"),
                (3, "rear_view_camera", "Parking", "Rear-view camera", "boolean", "", "", "active"),
                (4, "number_of_seats", "Seats", "Number of seats", "integer", "", "", "active"),
                (5, "engine_power", "Engine", "Power", "integer", "kW", "", "active"),
            ],
        )
        media_path = repository / "project" / "sources" / "dacia-pl-model-media-20260724.json"
        media_path.parent.mkdir(parents=True, exist_ok=True)
        media_path.write_text(
            json.dumps(
                {
                    "captured_on": "2026-07-24",
                    "models": {
                        "model_a": {
                            "source_page_url": "https://www.dacia.pl/samochody/model-a.html",
                            "image_url": "https://www.dacia.pl/media/model-a.png",
                            "source_name": "Dacia Polska",
                        },
                        "model_b": {
                            "source_page_url": "https://www.dacia.pl/samochody/model-b.html",
                            "image_url": "https://www.dacia.pl/media/model-b.png",
                            "source_name": "Dacia Polska",
                        },
                    },
                },
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
        return repository

    def catalog(
        self,
        root: Path,
        criteria: ShortlistCriteria | None = None,
    ) -> tuple[Path, dict[str, object]]:
        repository = self.fixture(root)
        return repository, collect_browser_catalog(
            repository,
            criteria or ShortlistCriteria(),
        )

    def test_catalog_contains_complete_snapshot_facets_and_provenance(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            _, catalog = self.catalog(Path(directory))
        self.assertEqual(catalog["as_of"], "2026-01-01")
        self.assertEqual(len(catalog["configurations"]), 4)
        self.assertEqual(
            [item["configuration_code"] for item in catalog["configurations"]],
            ["cfg_a", "cfg_c", "cfg_b", "cfg_d"],
        )
        self.assertEqual(
            [item["code"] for item in catalog["facets"]["models"]],
            ["model_a", "model_b"],
        )
        equipment = {
            item["code"]: item for item in catalog["facets"]["equipment"]
        }
        self.assertEqual(equipment["heated_steering_wheel"]["recorded_configurations"], 3)
        self.assertEqual(equipment["heated_steering_wheel"]["missing_configurations"], 1)
        first = catalog["configurations"][0]
        self.assertEqual(first["catalog_price"]["source_code"], "src_a")
        self.assertEqual(
            first["equipment"]["rear_view_camera"]["source_code"],
            "src_a",
        )
        self.assertEqual(
            first["comparison_values"]["engine_power::petrol"]["display_value"],
            "90 kW",
        )
        self.assertEqual(
            first["comparison_values"]["engine_power::petrol"]["label"],
            "Moc silnika",
        )
        self.assertEqual(first["model_media"]["source_name"], "Dacia Polska")

    def test_renderer_is_deterministic_offline_and_escapes_embedded_data(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            _, catalog = self.catalog(Path(directory))
        catalog["configurations"][0]["model_name"] = "A </script><script>alert(1)</script>"
        rendered = render_html(catalog)
        self.assertEqual(rendered, render_html(catalog))
        self.assertTrue(rendered.startswith("<!doctype html>"))
        self.assertNotIn("</script><script>alert(1)</script>", rendered)
        self.assertIn("\\u003c/script\\u003e", rendered)
        self.assertNotIn("http://", rendered)
        self.assertIn("https://www.dacia.pl/media/model-a.png", rendered)
        self.assertNotIn("https://example.com", rendered)
        for control in (
            "models",
            "versions",
            "transmissions",
            "powertrains",
            "fuel-types",
            "minimum-price",
            "maximum-price",
            "seats",
            "required-equipment",
        ):
            self.assertIn(f'id="{control}"', rendered)
        self.assertNotIn('id="required-standard-equipment"', rendered)
        self.assertLess(rendered.index('id="fuel-types"'), rendered.index('id="powertrains"'))
        self.assertIn('>Wyposażenie\n      <select id="required-equipment"', rendered)
        self.assertIn('.filters{display:grid;grid-template-columns:1fr', rendered)
        self.assertIn(':root{color-scheme:dark;', rendered)
        self.assertIn('class="price-range-row"', rendered)
        self.assertIn('id="seats"', rendered)
        self.assertNotIn('id="seats-mode"', rendered)
        self.assertIn("Zaznacz jedną lub kilka wartości.", rendered)
        self.assertIn('class="result-card-hero"', rendered)
        self.assertIn('class="configuration-code" hidden', rendered)

    def test_initial_cli_filters_are_embedded_without_reducing_catalog(self) -> None:
        criteria = ShortlistCriteria(
            models=("model_a",),
            transmissions=("automatic",),
            maximum_price=Decimal("95000"),
            required_equipment=("heated_steering_wheel",),
            required_standard_equipment=("navigation_system",),
        )
        with tempfile.TemporaryDirectory() as directory:
            _, catalog = self.catalog(Path(directory), criteria)
        self.assertEqual(len(catalog["configurations"]), 4)
        self.assertEqual(
            catalog["initial_filters"],
            {
                "models": ["model_a"],
                "versions": [],
                "transmissions": ["automatic"],
                "powertrains": [],
                "minimum_price_pln": None,
                "maximum_price_pln": "95000",
                "seats": None,
                "required_equipment": ["heated_steering_wheel"],
                "required_standard_equipment": ["navigation_system"],
            },
        )
        rendered = render_html(catalog)
        self.assertNotIn('id="required-standard-equipment"', rendered)
        self.assertIn("filters.required_standard_equipment || []", rendered)

    @unittest.skipUnless(shutil.which("node"), "Node.js is required")
    def test_equipment_facets_preserve_conflicting_selection_without_auto_removal(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            _, catalog = self.catalog(Path(directory))
        script = REPOSITORY / "tools" / "reporting" / "configuration_shortlist_browser.js"
        program = r"""
const fs = require("fs");
const api = require(process.argv[1]);
const catalog = JSON.parse(fs.readFileSync(0, "utf8"));
const state = api.reconcileEquipmentSelection(catalog, {
  models: ["model_b"], versions: [], transmissions: [], powertrains: [],
  required_equipment: ["heated_steering_wheel", "navigation_system"],
  required_standard_equipment: []
});
process.stdout.write(JSON.stringify(state));
"""
        completed = subprocess.run(
            ["node", "-e", program, str(script)],
            input=json.dumps(catalog, ensure_ascii=False),
            text=True,
            capture_output=True,
            check=True,
        )
        state = json.loads(completed.stdout)
        self.assertGreater(state["base_match_count"], 0)
        self.assertEqual(state["compatible_match_count"], 0)
        self.assertEqual(
            state["selected_equipment"],
            ["heated_steering_wheel", "navigation_system"],
        )
        self.assertEqual(state["removed_equipment"], [])
        self.assertTrue(state["selection_conflict"])
        self.assertEqual(state["addable_equipment"], [])

    @unittest.skipUnless(shutil.which("node"), "Node.js is required")
    def test_equipment_facets_include_partial_coverage_without_inference(self) -> None:
        script = REPOSITORY / "tools" / "reporting" / "configuration_shortlist_browser.js"
        program = r"""
const api = require(process.argv[1]);
const configurations = [
  { equipment: { complete_difference: { availability_status: "standard" }, missing_only: { availability_status: "standard" }, universal: { availability_status: "standard" } } },
  { equipment: { complete_difference: { availability_status: "not_available" }, universal: { availability_status: "optional" } } },
  { equipment: { complete_difference: { availability_status: "optional" }, missing_only: { availability_status: "not_available" }, universal: { availability_status: "standard" } } }
];
process.stdout.write(JSON.stringify({
  facets: api.differentiatingEquipmentCodes(configurations),
  missing: api.equipmentCoverage(configurations, "missing_only"),
  universal: api.equipmentCoverage(configurations, "universal")
}));
"""
        completed = subprocess.run(
            ["node", "-e", program, str(script)],
            text=True,
            capture_output=True,
            check=True,
        )
        result = json.loads(completed.stdout)
        self.assertEqual(result["facets"], ["complete_difference", "missing_only"])
        self.assertEqual(result["missing"]["missing"], 1)
        self.assertEqual(result["universal"]["available"], 3)

    @unittest.skipUnless(shutil.which("node"), "Node.js is required")
    def test_selected_equipment_hides_incompatible_alternatives(self) -> None:
        script = REPOSITORY / "tools" / "reporting" / "configuration_shortlist_browser.js"
        program = r"""
const api = require(process.argv[1]);
const catalog = {configurations: [
  {configuration_code: "a", model_code: "m", version_code: "v", transmission_type: "manual", powertrain_label: "p", catalog_price: {state: "missing"}, number_of_seats: {state: "missing"}, equipment: {cluster_10: {availability_status: "standard"}, cluster_3: {availability_status: "not_available"}, cabin_led: {availability_status: "standard"}, boot_light: {availability_status: "not_available"}, camera: {availability_status: "standard"}}},
  {configuration_code: "b", model_code: "m", version_code: "v", transmission_type: "manual", powertrain_label: "p", catalog_price: {state: "missing"}, number_of_seats: {state: "missing"}, equipment: {cluster_10: {availability_status: "optional"}, cluster_3: {availability_status: "not_available"}, cabin_led: {availability_status: "standard"}, boot_light: {availability_status: "not_available"}, camera: {availability_status: "not_available"}}},
  {configuration_code: "c", model_code: "m", version_code: "v", transmission_type: "manual", powertrain_label: "p", catalog_price: {state: "missing"}, number_of_seats: {state: "missing"}, equipment: {cluster_10: {availability_status: "not_available"}, cluster_3: {availability_status: "standard"}, cabin_led: {availability_status: "not_available"}, boot_light: {availability_status: "standard"}, camera: {availability_status: "standard"}}}
]};
const state = api.reconcileEquipmentSelection(catalog, {required_equipment: ["cluster_10"], required_standard_equipment: []});
process.stdout.write(JSON.stringify(state));
"""
        completed = subprocess.run(
            ["node", "-e", program, str(script)],
            text=True,
            capture_output=True,
            check=True,
        )
        state = json.loads(completed.stdout)
        self.assertEqual(state["compatible_match_count"], 2)
        self.assertIn("cluster_10", state["available_equipment"])
        self.assertIn("camera", state["addable_equipment"])
        self.assertNotIn("cluster_3", state["available_equipment"])
        self.assertNotIn("boot_light", state["available_equipment"])

    def test_equipment_search_hidden_contract_overrides_button_display(self) -> None:
        css = (REPOSITORY / "tools" / "reporting" / "configuration_shortlist_selection_html.py").read_text(encoding="utf-8")
        ui = (REPOSITORY / "tools" / "reporting" / "configuration_shortlist_v12.js").read_text(encoding="utf-8")
        self.assertIn(".equipment-choice[hidden]{display:none!important}", css)
        self.assertIn("system nie odznacza filtrów automatycznie", ui)

    def test_historical_catalog_uses_only_records_available_as_of_date(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            _, catalog = self.catalog(
                Path(directory),
                ShortlistCriteria(as_of="2025-06-01"),
            )
        self.assertEqual(catalog["as_of"], "2025-06-01")
        first = catalog["configurations"][0]
        self.assertEqual(first["configuration_code"], "cfg_a")
        self.assertEqual(first["catalog_price"]["amount"], "65000")
        self.assertEqual(first["number_of_seats"]["state"], "missing")
        self.assertEqual(first["equipment"], {})

    def test_cli_html_contains_full_catalog_while_json_remains_filtered(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            repository = self.fixture(root / "repository")
            json_path = root / "shortlist.json"
            html_path = root / "shortlist.html"
            result = cli.main(
                [
                    "--model",
                    "model_a",
                    "--transmission",
                    "automatic",
                    "--json",
                    str(json_path),
                    "--html",
                    str(html_path),
                ],
                repository=repository,
            )
            self.assertEqual(result, 0)
            report = json.loads(json_path.read_text(encoding="utf-8"))
            self.assertEqual(
                [item["configuration_code"] for item in report["results"]],
                ["cfg_b"],
            )
            html = html_path.read_text(encoding="utf-8")
            for code in ("cfg_a", "cfg_b", "cfg_c", "cfg_d"):
                self.assertIn(code, html)
            self.assertIn('"models":["model_a"]', html)


    @unittest.skipUnless(shutil.which("node"), "Node.js is required")
    def test_browser_control_contract_uses_clean_models_dependent_versions_and_multi_powertrains(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            _, catalog = self.catalog(Path(directory))
        rendered = render_html(catalog)
        self.assertIn('<label id="versions-field" hidden>Wersje', rendered)
        self.assertIn('<select id="versions" multiple size="5" disabled>', rendered)
        self.assertIn('<select id="transmissions"></select>', rendered)
        self.assertIn('<select id="powertrains" multiple size="5"></select>', rendered)
        self.assertIn('<select id="fuel-types">', rendered)
        self.assertIn("HTMLFormElement.prototype.reset.call(filters)", rendered)

        script = REPOSITORY / "tools" / "reporting" / "configuration_shortlist_browser.js"
        program = r"""
const api = require(process.argv[1]);
const versions = [
  {code: "a_one", name: "One", model_code: "model_a"},
  {code: "a_two", name: "Two", model_code: "model_a"},
  {code: "b_one", name: "One", model_code: "model_b"},
  {code: "b_two", name: "Three", model_code: "model_b"}
];
const configurations = [
  {model_code: "model_a", version_code: "a_one", fuel_type_code: "petrol", powertrain_label: "TCe 100"},
  {model_code: "model_a", version_code: "a_two", fuel_type_code: "lpg_petrol", powertrain_label: "Eco-G 120"},
  {model_code: "model_b", version_code: "b_one", fuel_type_code: "hybrid", powertrain_label: "Hybrid 155"},
  {model_code: "model_b", version_code: "b_two", fuel_type_code: "mhev", powertrain_label: "miękka hybryda-G 140 4×2", powertrain_code: "mild hybrid-G 140 auto 4x2"},
  {model_code: "model_a", version_code: "a_three", fuel_type_code: "mhev", powertrain_label: "miękka hybryda-G 140 4×2", powertrain_code: "mild hybrid-G 140 4x2"}
];
process.stdout.write(JSON.stringify({
  model: api.modelOptionLabel({code: "model_a", name: "Model A"}),
  version: api.versionOptionLabel(versions[0]),
  none: api.versionsForModels(versions, []).map((item) => item.code),
  modelA: api.versionsForModels(versions, ["model_a"]).map((item) => item.code),
  both: api.versionsForModels(versions, ["model_a", "model_b"]).map((item) => item.code),
  fuelFiltered: api.versionsForModels(versions, ["model_a"], configurations, ["lpg_petrol"]).map((item) => item.code),
  petrolEngines: api.powertrainsForSelection(configurations, ["model_a"], [], ["petrol"]),
  lpgEngines: api.powertrainsForSelection(configurations, ["model_a"], [], ["lpg_petrol"]),
  hybridEngines: api.powertrainsForSelection(configurations, [], [], ["hybrid"]),
  allEngines: api.powertrainsForSelection(configurations, [], [], []),
  duplicateLabels: api.powertrainsForSelection(configurations, [], [], ["mhev"]),
  strikerThumbnail: api.modelThumbnailMarkup({model_code: "striker", model_name: "Striker", model_media: {image_url: "https://www.dacia.pl/striker.png"}}),
  groups: api.versionGroupsForModels(versions, ["model_a"]).map((item) => ({name: item.name, codes: item.version_codes, compatible: item.compatible}))
}));
"""
        completed = subprocess.run(
            ["node", "-e", program, str(script)],
            text=True,
            capture_output=True,
            check=True,
        )
        result = json.loads(completed.stdout)
        self.assertEqual(result["model"], "Model A")
        self.assertNotIn("(", result["model"])
        self.assertEqual(result["version"], "One")
        self.assertEqual(result["none"], ["a_one", "a_two", "b_one", "b_two"])
        self.assertEqual(result["modelA"], ["a_one", "a_two", "b_one", "b_two"])
        self.assertEqual(result["both"], ["a_one", "a_two", "b_one", "b_two"])
        self.assertEqual(result["fuelFiltered"], ["a_one", "a_two", "b_one", "b_two"])
        self.assertEqual(result["petrolEngines"], ["TCe 100"])
        self.assertEqual(result["lpgEngines"], ["Eco-G 120"])
        self.assertEqual(result["hybridEngines"], ["Hybrid 155"])
        self.assertEqual(result["allEngines"], ["Eco-G 120", "Hybrid 155", "TCe 100", "miękka hybryda-G 140 4×2"])
        self.assertEqual(result["duplicateLabels"], ["miękka hybryda-G 140 4×2"])
        self.assertIn('src="https://www.dacia.pl/striker.png"', result["strikerThumbnail"])
        self.assertIn('class="model-photo-fallback"', result["strikerThumbnail"])
        self.assertIn("<svg", result["strikerThumbnail"])
        self.assertEqual(
  result["groups"],
  [
      {"name": "One", "codes": ["a_one", "b_one"], "compatible": True},
      {"name": "Two", "codes": ["a_two"], "compatible": True},
      {"name": "Three", "codes": ["b_two"], "compatible": False},
  ],
        )

        selection_script = REPOSITORY / "tools" / "reporting" / "configuration_shortlist_selection.js"
        selection_program = r"""
const api = require(process.argv[1]);
const catalog = {
  configurations: [
    {configuration_code: "a", model_name: "A", version_name: "One", powertrain_label: "Eco-G", transmission_type: "manual", catalog_price: {state: "missing"}, number_of_seats: {state: "missing"}, comparison_values: {"upholstery_variant::all": {display_value: "tapicerka czarna", source_code: "cennik"}, "particulate_filter::all": {display_value: "tak", source_code: "cennik"}}, equipment: {upholstery_variant: {availability_status: "standard"}, particulate_filter: {availability_status: "standard"}, wheel_material: {availability_status: "standard"}}},
    {configuration_code: "b", model_name: "B", version_name: "Two", powertrain_label: "TCe", transmission_type: "manual", catalog_price: {state: "missing"}, number_of_seats: {state: "missing"}, comparison_values: {}, equipment: {upholstery_variant: {availability_status: "standard"}, particulate_filter: {availability_status: "standard"}, wheel_material: {availability_status: "standard"}}}
  ],
  facets: {
    comparison_values: [{key: "upholstery_variant::all", attribute_code: "upholstery_variant", label: "Wariant tapicerki", category: "Seats", data_type: "string"}, {key: "particulate_filter::all", attribute_code: "particulate_filter", label: "Filtr cząstek stałych", category: "Safety", data_type: "boolean"}],
    equipment: [
      {code: "upholstery_variant", name: "Wariant tapicerki", category: "Seats", data_type: "string"},
      {code: "particulate_filter", name: "Filtr cząstek stałych", category: "Safety", data_type: "boolean"},
      {code: "wheel_material", name: "Materiał obręczy kół", category: "Wheels", data_type: "string"}
    ]
  }
};
const rows = api.comparisonRows(catalog, ["a", "b"], []).rows;
const nonBooleanStatuses = ["standard", "optional", "not_available", "unknown"].map(status => {
  catalog.configurations[1].equipment.upholstery_variant.availability_status = status;
  const current = api.comparisonRows(catalog, ["a", "b"], []).rows;
  return current.find(row => row.label === "Wariant tapicerki").values[1];
});
process.stdout.write(JSON.stringify({
  upholstery: rows.filter(row => row.label === "Wariant tapicerki").map(row => row.values),
  particulate: rows.filter(row => row.label === "Filtr cząstek stałych").map(row => row.values),
  upholsteryRows: rows.filter(row => row.label === "Wariant tapicerki").length,
  nonBooleanStatuses,
  materialStatusOnly: rows.find(row => row.label === "Materiał obręczy kół").values,
  labels: rows.map(row => row.label)
}));
"""
        completed = subprocess.run(
            ["node", "-e", selection_program, str(selection_script)],
            text=True,
            capture_output=True,
            check=True,
        )
        merged = json.loads(completed.stdout)
        self.assertEqual(merged["upholsteryRows"], 1)
        self.assertEqual(merged["upholstery"], [["tapicerka czarna", "brak wpisu w bazie"]])
        self.assertEqual(merged["particulate"], [["tak", "tak"]])
        self.assertEqual(
            merged["nonBooleanStatuses"],
            ["brak wpisu w bazie"] * 4,
        )
        self.assertEqual(
            merged["materialStatusOnly"],
            ["brak wpisu w bazie", "brak wpisu w bazie"],
        )
        self.assertEqual(len(merged["labels"]), len(set(merged["labels"])))

        self.assertIn('<fieldset id="seats-fieldset" class="seat-filter"', rendered)
        self.assertIn('<div id="seats" class="seat-options"></div>', rendered)
        self.assertIn('type="checkbox" name="seats"', rendered)

        fuel_program = r"""
const api = require(process.argv[1]);
const tribrid = {powertrain_code: "tribrid 150 4x4", fuel_type_code: ""};
const explicitLpg = {powertrain_code: "Eco-G 120", fuel_type_code: "lpg_petrol"};
const petrol = {powertrain_code: "TCe 100", fuel_type_code: "petrol"};
process.stdout.write(JSON.stringify({
  tribridFuel: api.effectiveFuelTypeCode(tribrid),
  tribridMatchesLpg: api.matchesFuelTypes(tribrid, ["lpg_petrol"]),
  tribridMatchesPetrolOnly: api.matchesFuelTypes(tribrid, ["petrol"]),
  lpgMatches: api.matchesFuelTypes(explicitLpg, ["lpg_petrol"]),
  petrolMatches: api.matchesFuelTypes(petrol, ["petrol"]),
  markup: api.seatOptionMarkup([5, 7])
}));
"""
        completed = subprocess.run(
            ["node", "-e", fuel_program, str(script)],
            text=True,
            capture_output=True,
            check=True,
        )
        result = json.loads(completed.stdout)
        self.assertEqual(result["tribridFuel"], "lpg_petrol")
        self.assertTrue(result["tribridMatchesLpg"])
        self.assertFalse(result["tribridMatchesPetrolOnly"])
        self.assertTrue(result["lpgMatches"])
        self.assertTrue(result["petrolMatches"])
        self.assertIn('type="checkbox"', result["markup"])
        self.assertIn('value="5"', result["markup"])
        self.assertIn('value="7"', result["markup"])

    def run_node(
        self,
        catalog: dict[str, object],
        scenarios: list[dict[str, object]],
    ) -> list[dict[str, object]]:
        script = REPOSITORY / "tools" / "reporting" / "configuration_shortlist_browser.js"
        program = r"""
const fs = require("fs");
const api = require(process.argv[1]);
const input = JSON.parse(fs.readFileSync(0, "utf8"));
const output = input.scenarios.map((criteria) => {
  const outcome = api.filterCatalog(input.catalog, criteria);
  return {
    codes: outcome.results.map((item) => item.configuration_code),
    summary: outcome.summary
  };
});
process.stdout.write(JSON.stringify(output));
"""
        completed = subprocess.run(
            ["node", "-e", program, str(script)],
            input=json.dumps(
                {"catalog": catalog, "scenarios": scenarios},
                ensure_ascii=False,
            ),
            text=True,
            capture_output=True,
            check=True,
        )
        return json.loads(completed.stdout)

    @unittest.skipUnless(shutil.which("node"), "Node.js is required")
    def test_javascript_filter_matches_python_engine(self) -> None:
        scenarios = [
            ShortlistCriteria(),
            ShortlistCriteria(models=("model_a",)),
            ShortlistCriteria(
                transmissions=("automatic",),
                maximum_price=Decimal("95000"),
            ),
            ShortlistCriteria(seats=7),
            ShortlistCriteria(
                required_equipment=("heated_steering_wheel",),
            ),
            ShortlistCriteria(
                required_standard_equipment=(
                    "heated_steering_wheel",
                ),
            ),
            ShortlistCriteria(
                required_equipment=("navigation_system",),
            ),
        ]
        with tempfile.TemporaryDirectory() as directory:
            repository, catalog = self.catalog(Path(directory))
            browser = self.run_node(
                catalog,
                [
                    {
                        "models": list(item.models),
                        "versions": list(item.versions),
                        "transmissions": list(item.transmissions),
                        "powertrains": list(item.powertrains),
                        "minimum_price_pln": (
                            str(item.minimum_price)
                            if item.minimum_price is not None
                            else None
                        ),
                        "maximum_price_pln": (
                            str(item.maximum_price)
                            if item.maximum_price is not None
                            else None
                        ),
                        "seats": item.seats,
                        "required_equipment": list(
                            item.required_equipment
                        ),
                        "required_standard_equipment": list(
                            item.required_standard_equipment
                        ),
                    }
                    for item in scenarios
                ],
            )
            expected = [collect_report(repository, item) for item in scenarios]
        for browser_result, python_result in zip(browser, expected):
            self.assertEqual(
                browser_result["codes"],
                [
                    item["configuration_code"]
                    for item in python_result["results"]
                ],
            )
            self.assertEqual(
                browser_result["summary"],
                python_result["summary"],
            )

    @unittest.skipUnless(shutil.which("node"), "Node.js is required")
    def test_browser_seat_filter_supports_multiple_values_and_minimum_mode(self) -> None:
        script = REPOSITORY / "tools" / "reporting" / "configuration_shortlist_browser.js"
        program = r"""
const api = require(process.argv[1]);
const base = {
  model_code: "m", version_code: "v", transmission_type: "manual",
  powertrain_label: "p", catalog_price: {state: "missing"},
  equipment: {}
};
const catalog = {configurations: [
  {...base, configuration_code: "five", number_of_seats: {state: "recorded", value: "5"}},
  {...base, configuration_code: "seven", number_of_seats: {state: "recorded", value: "7"}},
  {...base, configuration_code: "four", number_of_seats: {state: "recorded", value: "4"}},
  {...base, configuration_code: "eight", number_of_seats: {state: "recorded", value: "8"}}
]};
const either = api.filterCatalog(catalog, {seats: ["5", "7"]}).results.map(x => x.configuration_code);
const minimum = api.filterCatalog(catalog, {seats: ["5", "7"], seats_mode: "minimum"}).results.map(x => x.configuration_code);
process.stdout.write(JSON.stringify({either, minimum}));
"""
        completed = subprocess.run(
            ["node", "-e", program, str(script)],
            text=True,
            capture_output=True,
            check=True,
        )
        result = json.loads(completed.stdout)
        self.assertCountEqual(result["either"], ["five", "seven"])
        self.assertCountEqual(result["minimum"], ["five", "seven", "eight"])

    @unittest.skipUnless(shutil.which("node"), "Node.js is required")
    def test_browser_only_search_filters_labels_without_mutating_catalog(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            _, catalog = self.catalog(Path(directory))
        result = self.run_node(
            catalog,
            [{"search": "hybrid", "required_equipment": []}],
        )[0]
        self.assertEqual(result["codes"], ["cfg_c", "cfg_d"])
        self.assertEqual(len(catalog["configurations"]), 4)
        self.assertEqual(
            result["summary"]["exclusion_reason_counts"],
            {"search": 2},
        )


    def test_lpg_petrol_filter_keeps_existing_mild_hybrid_g_configurations(self) -> None:
        catalog = collect_browser_catalog(REPOSITORY, ShortlistCriteria())
        target_code = "striker_essential_mildhybridg140_4x2_manual"
        target = next(
            item for item in catalog["configurations"]
            if item["configuration_code"] == target_code
        )
        self.assertEqual(target["fuel_type_code"], "lpg_petrol")
        result = self.run_node(catalog, [{"fuel_types": ["lpg_petrol"]}])[0]
        self.assertIn(target_code, result["codes"])

        selection_script = REPOSITORY / "tools" / "reporting" / "configuration_shortlist_selection.js"
        comparison_program = r"""
const fs = require("fs");
const api = require(process.argv[1]);
const catalog = JSON.parse(fs.readFileSync(0, "utf8"));
const codes = catalog.configurations.map(item => item.configuration_code);
const rows = api.comparisonRows(catalog, codes, []).rows;
const labels = rows.map(row => row.label);
const duplicateLabels = [...new Set(labels.filter((label, index) => labels.indexOf(label) !== index))];
const typeByCode = new Map([
  ...catalog.facets.comparison_values,
  ...catalog.facets.equipment
].map(facet => [facet.attribute_code || facet.code, facet.data_type]));
const propertyRows = rows.filter(row => {
  const code = row.comparison_value_key
    ? row.comparison_value_key.split("::")[0]
    : row.equipment_code;
  return typeByCode.has(code) && typeByCode.get(code) !== "boolean";
});
const invalidPropertyValues = propertyRows.flatMap(row => row.values)
  .filter(value => ["seryjne", "opcjonalne", "niedostępne", "status nieustalony"].includes(String(value).toLocaleLowerCase("pl")));
process.stdout.write(JSON.stringify({duplicateLabels, invalidPropertyValues, rowCount: rows.length}));
"""
        completed = subprocess.run(
            ["node", "-e", comparison_program, str(selection_script)],
            input=json.dumps(catalog, ensure_ascii=False),
            text=True,
            capture_output=True,
            check=True,
        )
        audit = json.loads(completed.stdout)
        self.assertEqual(audit["duplicateLabels"], [])
        self.assertEqual(audit["invalidPropertyValues"], [])

    def test_jogger_injection_records_are_present_in_browser_comparison_catalog(self) -> None:
        catalog = collect_browser_catalog(REPOSITORY, ShortlistCriteria())
        configuration = next(
            item for item in catalog["configurations"]
            if item["configuration_code"] == "jogger_expression_5seat_ecog120_automatic"
        )
        values = configuration["comparison_values"]
        self.assertIn("injection_type::petrol", values)
        self.assertIn("injection_type::lpg", values)
        self.assertEqual(values["injection_type::petrol"]["display_value"], "wtrysk bezpośredni")
        self.assertEqual(values["injection_type::lpg"]["display_value"], "wtrysk pośredni")

    @unittest.skipUnless(shutil.which("node"), "Node.js is required")
    def test_performance_comparison_label_includes_selected_gear(self) -> None:
        script = REPOSITORY / "tools" / "reporting" / "configuration_shortlist_selection.js"
        program = r"""
const api = require(process.argv[1]);
process.stdout.write(api.comparisonValueLabel({
  label: "Elastyczność 80–120 km/h",
  fuel_type_label: "LPG",
  gear_number: "4"
}));
"""
        completed = subprocess.run(
            ["node", "-e", program, str(script)],
            text=True,
            capture_output=True,
            check=True,
        )
        self.assertEqual(completed.stdout, "Elastyczność 80–120 km/h — LPG — 4. bieg")
        selection_script = REPOSITORY / "tools" / "reporting" / "configuration_shortlist_selection.js"
        self.assertIn("rows.sort(categoryOrder);", selection_script.read_text(encoding="utf-8"))

    def test_active_comparison_attributes_have_unique_polish_master_and_display_names(self) -> None:
        with (REPOSITORY / "data" / "master" / "attributes.csv").open(encoding="utf-8-sig", newline="") as stream:
            attributes = list(csv.DictReader(stream))
        labels = json.loads(
            (REPOSITORY / "tools" / "reporting" / "configuration_attribute_labels_pl.json").read_text(encoding="utf-8")
        )
        with (REPOSITORY / "data" / "master" / "configuration_attribute_values.csv").open(encoding="utf-8-sig", newline="") as stream:
            values = list(csv.DictReader(stream))
        active_codes = {row["attribute_code"] for row in values}
        names = [row["name"].strip().casefold() for row in attributes]
        self.assertEqual(len(names), len(set(names)), "Master attribute names must be unique.")
        self.assertTrue(active_codes.issubset(labels), "Every active comparison attribute needs a Polish label.")
        visible_names = [labels[code].casefold() for code in active_codes]
        self.assertEqual(len(visible_names), len(set(visible_names)), "Active comparison labels must be unique.")

    def test_powertrain_and_transmission_labels_are_polish(self) -> None:
        self.assertEqual(html_report._transmission_label_pl("automatic"), "automatyczna")
        self.assertEqual(html_report._transmission_label_pl("manual"), "manualna")
        self.assertEqual(html_report._powertrain_label_pl("mild hybrid-G 140 auto 4x2"), "miękka hybryda-G 140 4×2")
        self.assertEqual(html_report._powertrain_label_pl("hybrid 155 4x2"), "pełna hybryda 155 4×2")
        self.assertEqual(html_report._powertrain_label_pl("hybrid-G 150 4x4"), "hybryda-G 150 4×4")
        self.assertEqual(html_report._powertrain_label_pl("tribrid 150 4x4"), "tribrid 150 4×4")
        self.assertEqual(html_report._powertrain_label_pl("electric 70"), "napęd elektryczny 70")
        self.assertEqual(html_report._powertrain_label_pl("Eco-G 120"), "Eco-G 120")
        self.assertEqual(html_report._powertrain_label_pl("TCe 100"), "TCe 100")
        self.assertEqual(offer_page.drive_label_pl("electric 70"), "napęd elektryczny 70")
        self.assertEqual(offer_page.drive_label_pl("hybrid 155"), "pełna hybryda 155")
        self.assertEqual(offer_page.drive_label_pl("hybrid-G 150 4x4"), "hybryda-G 150 4x4")
        self.assertEqual(offer_page.drive_label_pl("mild hybrid 140 4x2"), "miękka hybryda 140 4x2")
        self.assertEqual(offer_page.drive_label_pl("mild hybrid-G 140 4x2"), "miękka hybryda-G 140 4x2")
        self.assertEqual(offer_page.drive_label_pl("tribrid 150 4x4"), "tribrid 150 4x4")
        self.assertEqual(offer_page.drive_label_pl("Eco-G 120"), "Eco-G 120")
        self.assertEqual(offer_page.drive_label_pl("TCe 110"), "TCe 110")

    def test_cargo_context_labels_are_polish_and_distinguish_measurement_basis(self) -> None:
        vda = html_report._cargo_context_label({
            "measurement_basis_code": "vda_iso_3832",
            "second_row_state_code": "upright",
            "compartment_code": "main_luggage_compartment",
        })
        litres = html_report._cargo_context_label({
            "measurement_basis_code": "ordinary_litre",
            "second_row_state_code": "upright",
            "compartment_code": "main_luggage_compartment",
        })
        self.assertIn("VDA / ISO 3832", vda)
        self.assertIn("litry", litres)
        self.assertIn("główna przestrzeń bagażowa", vda)
        self.assertNotEqual(vda, litres)
        self.assertNotIn("ordinary_litre", litres)
        self.assertNotIn("main_luggage_compartment", vda)

    def test_comparison_attribute_identity_unifies_legacy_wheel_material_values(self) -> None:
        for raw in ("stalowe", "steel"):
            self.assertEqual(
                html_report.comparison_attribute_identity("wheel_finish", raw),
                ("wheel_material", "stalowe"),
            )
        for raw in ("aluminiowe", "alloy"):
            self.assertEqual(
                html_report.comparison_attribute_identity("wheel_finish", raw),
                ("wheel_material", "aluminiowe"),
            )
        self.assertEqual(
            html_report.comparison_attribute_identity("wheel_finish", "czarne aluminiowe"),
            ("wheel_finish", "czarne"),
        )

    def test_real_wheel_finishes_remain_separate_from_material(self) -> None:
        expected = {
            "black": "czarne",
            "bi-tone": "dwukolorowe",
            "diamond-cut": "diamentowane",
        }
        for raw, normalized in expected.items():
            self.assertEqual(
                html_report.comparison_attribute_identity("wheel_finish", raw),
                ("wheel_finish", normalized),
            )
        for raw, normalized in {
            "czarne aluminiowe": "czarne",
            "black alloy": "czarne",
            "ciemne stalowe": "ciemne",
        }.items():
            self.assertEqual(
                html_report.comparison_attribute_identity("wheel_finish", raw),
                ("wheel_finish", normalized),
            )

    def test_reviewed_attribute_aliases_share_canonical_comparison_row(self) -> None:
        aliases = {
            "drive_layout": "drive_type",
            "vehicle_length": "overall_length",
            "vehicle_height": "overall_height",
            "number_of_cylinders": "cylinder_count",
            "number_of_gears": "gear_count",
            "approach_angle": "offroad_approach_angle",
            "departure_angle": "offroad_departure_angle",
            "payload": "maximum_payload",
            "turning_circle_between_kerbs": "turning_circle",
            "roof_load_capacity": "roof_load",
            "traction_motor_power": "electric_motor_power",
        }
        for alias, canonical in aliases.items():
            self.assertEqual(
                html_report.comparison_attribute_identity(alias, "source-value", aliases),
                (canonical, "source-value"),
            )
        registered_aliases = html_report._attribute_aliases(REPOSITORY / "data" / "master")
        for alias, canonical in {
            "payload": "maximum_payload",
            "turning_circle_between_kerbs": "turning_circle",
            "roof_load_capacity": "roof_load",
            "traction_motor_power": "electric_motor_power",
        }.items():
            self.assertEqual(registered_aliases[alias], canonical)

    def test_wheel_material_projection_preserves_original_source_identity(self) -> None:
        state = html_report._technical_value_state(
            {
                "attribute_code": "wheel_finish",
                "value": "stalowe",
                "fuel_type_code": "",
                "gear_number": "",
                "observation_date": "2026-11-02",
                "source_code": "source-a",
            },
            {"code": "wheel_finish", "name": "Wheel finish", "category": "Wheels", "data_type": "string", "unit": ""},
            {"wheel_material": "Materiał obręczy kół", "wheel_finish": "Wykończenie obręczy kół"},
            {},
        )
        self.assertEqual(state["attribute_code"], "wheel_material")
        self.assertEqual(state["key"], "wheel_material::all")
        self.assertEqual(state["display_value"], "stalowe")
        self.assertEqual(state["source_attribute_code"], "wheel_finish")
        self.assertEqual(state["source_value"], "stalowe")
        self.assertEqual(
            html_report.comparison_attribute_identity("wheel_material", "steel"),
            ("wheel_material", "stalowe"),
        )
        self.assertEqual(
            html_report.comparison_attribute_identity("wheel_design", "stalowe"),
            ("wheel_material", "stalowe"),
        )
        self.assertEqual(
            html_report.comparison_attribute_identity("wheel_design", "aluminiowe, TERGAN 215 diamentowane"),
            ("wheel_design", "TERGAN 215 diamentowane"),
        )
        self.assertEqual(
            html_report.comparison_attribute_identity("spare_wheel_type", "tyre repair kit"),
            ("spare_wheel_type", "zestaw do naprawy opon"),
        )
        sources = {
            "configurator": {"title": "Dacia configurator", "source_type": "configurator_capture"},
            "brochure": {"title": "Dacia broszura", "source_type": "brochure_pdf"},
            "cennik": {"title": "Dacia cennik MY26", "file_path": "PDF/Cenniki/current.pdf", "source_type": "configuration_pdf"},
        }
        observations = [
            {"configuration_code": "cfg", "attribute_code": "upholstery_variant", "fuel_type_code": "", "gear_number": "", "_cargo_context_signature": "", "observation_date": "2026-12-01", "source_code": "configurator", "code": "a"},
            {"configuration_code": "cfg", "attribute_code": "upholstery_variant", "fuel_type_code": "", "gear_number": "", "_cargo_context_signature": "", "observation_date": "2026-11-01", "source_code": "brochure", "code": "b"},
            {"configuration_code": "cfg", "attribute_code": "upholstery_variant", "fuel_type_code": "", "gear_number": "", "_cargo_context_signature": "", "observation_date": "2026-10-01", "source_code": "cennik", "code": "c"},
            {"configuration_code": "cfg", "attribute_code": "upholstery_variant", "fuel_type_code": "", "gear_number": "", "_cargo_context_signature": "", "observation_date": "2026-11-02", "source_code": "cennik", "code": "d"},
        ]
        preferred = html_report._latest_source_preferred(
            observations,
            ("configuration_code", "attribute_code", "fuel_type_code", "gear_number", "_cargo_context_signature"),
            "observation_date",
            "2026-12-30",
            sources,
        )
        self.assertEqual(preferred[("cfg", "upholstery_variant", "", "", "")]["source_code"], "cennik")
        self.assertEqual(preferred[("cfg", "upholstery_variant", "", "", "")]["code"], "d")


    def test_striker_uses_the_same_packshot_variant_as_other_model_thumbnails(self) -> None:
        media_path = REPOSITORY / "project" / "sources" / "dacia-pl-model-media-20260724.json"
        media = json.loads(media_path.read_text(encoding="utf-8"))["models"]
        standard_prefix = (
            "https://www.dacia.pl/agg/vn/unique/"
            "ONE_DACIA_PP_XLARGE_DENSITY1/d_brandSite_carPicker_1.png?uri="
        )
        self.assertTrue(media["striker"]["image_url"].startswith(standard_prefix))
        self.assertTrue(media["duster_iii"]["image_url"].startswith(standard_prefix))
        self.assertTrue(media["bigster"]["image_url"].startswith(standard_prefix))





if __name__ == "__main__":
    unittest.main()

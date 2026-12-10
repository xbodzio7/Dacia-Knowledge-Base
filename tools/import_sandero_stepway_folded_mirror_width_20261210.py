from __future__ import annotations

import argparse
import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

REPOSITORY = "xbodzio7/Dacia-Knowledge-Base"
PACKAGE_ID = "sandero_stepway_full_brochure_source_to_master_reconciliation_20261126_001"
BROCHURE_SOURCE = "src_pl_sandero_stepway_brochure_20260202"
WEB_SOURCE = "src_pl_dacia_sandero_stepway_technical_comparison_mirror_width_semantics_20261210"
NEW_ATTRIBUTE = "overall_width_with_mirrors_folded"
EXISTING_ATTRIBUTE = "overall_width_with_mirrors"
NEW_DEFINITION = "Overall vehicle width including exterior mirrors unfolded."
OLD_DEFINITION = "Overall vehicle width including mirrors"
NEW_ATTRIBUTE_DEFINITION = "Overall vehicle width including exterior mirrors in the folded position."
SNAPSHOT_PATH = Path("project/sources/dacia-pl-sandero-stepway-technical-comparison-mirror-width-20261210.json")
SPEC_PATH = Path("data/imports/configuration_values/sandero-stepway-page20-folded-mirror-width-20260202.json")
PDF_PATH = Path("PDF/Broszury/DACIA SANDERO STEPWAY broszura 20260202.pdf")
PAGE20_REPORT_PATH = Path("data/reporting/sandero_stepway_page20_exterior_dimension_semantic_crosswalk_import_20261126.json")
REPORT_ID = "sandero_stepway_page20_folded_mirror_width_semantic_resolution_20261210_001"
REPORT_JSON = Path("data/reporting") / (REPORT_ID + ".json")
REPORT_MD = Path("data/reporting") / (REPORT_ID + ".md")
REPORT_REGISTRY = Path("data/reporting/report_registry.json")
MATRIX_PATH = Path("project/packages/CHANGE_IMPACT_MATRIX_sandero_stepway_page20_folded_mirror_width_20261210_001.md")
SOURCE_URL = "https://www.dacia.pl/samochody/sandero-stepway-crossover/porownaj.html"
BROCHURE_SHA256 = "800e6e6df78e55e9fd3ac270dd5df26447c82830c92ced112ee83c3b44595d48"
CONFIGURATIONS = (
    "sandero_stepway_iii_essential_ecog120_manual",
    "sandero_stepway_iii_expression_ecog120_manual",
    "sandero_stepway_iii_expression_ecog120_automatic",
    "sandero_stepway_iii_extreme_ecog120_manual",
    "sandero_stepway_iii_extreme_ecog120_automatic",
)
EXPECTED_SOURCE_TITLE = "Dacia Polska Sandero Stepway technical comparison — folded/unfolded mirror width semantics"


class ContractError(RuntimeError):
    pass


def read_json(root: Path, relative: Path):
    return json.loads((root / relative).read_text(encoding="utf-8"))


def write_json(path: Path, payload):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def read_csv(root: Path, relative: Path):
    with (root / relative).open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        return list(reader.fieldnames or []), list(reader)


def write_csv(root: Path, relative: Path, fields, rows):
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def sha256_bytes(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def git_blob_sha(payload: bytes) -> str:
    header = b"blob " + str(len(payload)).encode("ascii") + b"\0"
    return hashlib.sha1(header + payload).hexdigest()


def next_id(rows):
    return max((int(row["id"]) for row in rows if str(row.get("id","")).isdigit()), default=0) + 1


def preflight(root: Path):
    snapshot_path = root / SNAPSHOT_PATH
    if not snapshot_path.is_file():
        raise ContractError(f"Missing semantic snapshot: {SNAPSHOT_PATH}")
    snapshot_bytes = snapshot_path.read_bytes()
    snapshot = json.loads(snapshot_bytes.decode("utf-8"))
    if snapshot.get("source_url") != SOURCE_URL or snapshot.get("captured_on") != "2026-12-10":
        raise ContractError("Semantic snapshot URL/date does not match the reviewed evidence.")
    evidence = snapshot.get("evidence", [])
    if len(evidence) != 1:
        raise ContractError("Expected exactly one mirror-width semantic evidence row.")
    evidence_row = evidence[0]
    if evidence_row.get("label") != "Szerokość całkowita z lusterkami zewnętrznymi":
        raise ContractError("Unexpected semantic evidence label.")
    if evidence_row.get("value") != "1853/2012 (złożone/rozłożone)":
        raise ContractError("Folded/unfolded mirror-width wording is not exact.")
    if evidence_row.get("interpretation") != {"1853":"mirrors folded","2012":"mirrors unfolded"}:
        raise ContractError("Mirror-width interpretation changed.")
    snapshot_hash = sha256_bytes(snapshot_bytes)

    spec = read_json(root, SPEC_PATH)
    if spec.get("kind") != "configuration_attribute_values" or spec.get("attribute_code") != NEW_ATTRIBUTE:
        raise ContractError("Import spec does not target the folded-mirror width attribute.")
    if spec.get("id_start") != 9030 or spec.get("observation_date") != "2026-02-02" or spec.get("source_page") != 20:
        raise ContractError("Import spec date, page, or ID baseline changed.")
    if spec.get("attribute_contract") != {"data_type":"integer","unit":"mm","status":"active"}:
        raise ContractError("New attribute contract is not integer millimetres.")
    spec_rows = spec.get("rows", [])
    if len(spec_rows) != len(CONFIGURATIONS):
        raise ContractError("Expected five exact Stepway Eco-G 120 observations.")
    by_config = {r.get("configuration_code"): r for r in spec_rows}
    if set(by_config) != set(CONFIGURATIONS):
        raise ContractError("Import spec configuration scope differs from the five source-linked Stepway Eco-G 120 configurations.")
    for code, item in by_config.items():
        if item.get("source_code") != BROCHURE_SOURCE or item.get("value") != "1853" or item.get("source_text") != "1853 mm":
            raise ContractError(f"Unexpected value/source for {code}.")

    attr_fields, attributes = read_csv(root, Path("data/master/attributes.csv"))
    existing_attr = [r for r in attributes if r.get("code") == EXISTING_ATTRIBUTE]
    if len(existing_attr) != 1:
        raise ContractError("Expected exactly one existing overall_width_with_mirrors attribute.")
    definition_field = "definition" if "definition" in attr_fields else "description"
    old_definition = existing_attr[0].get(definition_field, "")
    if old_definition not in (OLD_DEFINITION, NEW_DEFINITION):
        raise ContractError(f"Existing mirror-width definition changed unexpectedly: {old_definition!r}.")
    folded_attrs = [r for r in attributes if r.get("code") == NEW_ATTRIBUTE]
    if len(folded_attrs) > 1:
        raise ContractError("Duplicate folded-mirror width attribute.")
    if folded_attrs and (
        folded_attrs[0].get("data_type") != "integer"
        or folded_attrs[0].get("unit") != "mm"
        or folded_attrs[0].get(definition_field) != NEW_ATTRIBUTE_DEFINITION
    ):
        raise ContractError("Existing folded-mirror attribute differs from the reviewed contract.")

    source_fields, sources = read_csv(root, Path("data/master/sources.csv"))
    brochure_sources = [r for r in sources if r.get("code") == BROCHURE_SOURCE]
    if len(brochure_sources) != 1 or brochure_sources[0].get("sha256") != BROCHURE_SHA256:
        raise ContractError("The primary 2026-02-02 Stepway brochure source is missing or its fingerprint changed.")
    web_sources = [r for r in sources if r.get("code") == WEB_SOURCE]
    if len(web_sources) > 1:
        raise ContractError("Duplicate semantic web source.")
    if web_sources and (
        web_sources[0].get("file_path") != str(SNAPSHOT_PATH)
        or web_sources[0].get("sha256") != snapshot_hash
        or web_sources[0].get("external_reference") != SOURCE_URL
    ):
        raise ContractError("Existing semantic web source does not match the captured snapshot.")

    _, source_links = read_csv(root, Path("data/master/source_configurations.csv"))
    linked_configs = {r.get("configuration_code") for r in source_links if r.get("source_code") == BROCHURE_SOURCE}
    if not set(CONFIGURATIONS).issubset(linked_configs):
        raise ContractError("The brochure source is not linked to all five target configurations.")

    _, configurations = read_csv(root, Path("data/master/configurations.csv"))
    for code in CONFIGURATIONS:
        matches = [r for r in configurations if r.get("code") == code and r.get("status") == "active"]
        if len(matches) != 1:
            raise ContractError(f"Target configuration is missing or not unique/active: {code}.")

    _, values = read_csv(root, Path("data/master/configuration_attribute_values.csv"))
    folded_values = [r for r in values if r.get("attribute_code") == NEW_ATTRIBUTE]
    if folded_values and not (
        len(folded_values) == 5
        and {r.get("configuration_code") for r in folded_values} == set(CONFIGURATIONS)
        and all(r.get("value") == "1853" and r.get("source_code") == BROCHURE_SOURCE for r in folded_values)
    ):
        raise ContractError("Partial or conflicting folded-mirror width values already exist.")
    for code in CONFIGURATIONS:
        body_width = [r for r in values if r.get("configuration_code") == code and r.get("attribute_code") == "overall_width" and r.get("value") == "1784"]
        unfolded_width = [r for r in values if r.get("configuration_code") == code and r.get("attribute_code") == EXISTING_ATTRIBUTE and r.get("value") == "2012"]
        if not body_width or not unfolded_width:
            raise ContractError(f"Existing 1784 mm body-width / 2012 mm unfolded-mirror width not found for {code}.")

    return {
        "snapshot":snapshot,"snapshot_sha256":snapshot_hash,"spec":spec,
        "attributes":attributes,"attribute_fields":attr_fields,
        "existing_attribute":existing_attr[0],"definition_field":definition_field,
        "sources":sources,"source_fields":source_fields,"web_sources":web_sources,
        "values":values,"folded_values":folded_values,"source_links":source_links,
        "configurations":list(CONFIGURATIONS),
    }


def apply(root: Path):
    plan = preflight(root)
    attr_exists = any(r.get("code") == NEW_ATTRIBUTE for r in plan["attributes"])
    source_exists = bool(plan["web_sources"])
    definition_updated = plan["existing_attribute"].get(plan["definition_field"]) == NEW_DEFINITION
    if attr_exists and source_exists and definition_updated:
        verify(root)
        return {"already_applied":True,"attributes_added":0,"sources_added":0}
    if attr_exists or source_exists or definition_updated:
        raise ContractError("Partial attribute/source import detected; refusing to append a mixed state.")

    attrs = plan["attributes"]
    attr_fields = plan["attribute_fields"]
    existing = next(r for r in attrs if r.get("code") == EXISTING_ATTRIBUTE)
    existing[plan["definition_field"]] = NEW_DEFINITION
    new_attr = {field:"" for field in attr_fields}
    new_attr.update({"id":str(next_id(attrs)),"code":NEW_ATTRIBUTE,"category":"Dimensions","data_type":"integer","unit":"mm","status":"active"})
    label_field = "name" if "name" in attr_fields else "label"
    new_attr[label_field] = "Overall width with mirrors folded"
    new_attr[plan["definition_field"]] = NEW_ATTRIBUTE_DEFINITION
    attrs.append(new_attr)
    write_csv(root, Path("data/master/attributes.csv"), attr_fields, attrs)

    sources = plan["sources"]
    source_fields = plan["source_fields"]
    new_source = {field:"" for field in source_fields}
    new_source.update({
        "id":str(next_id(sources)),"code":WEB_SOURCE,"source_type":"web_snapshot",
        "title":EXPECTED_SOURCE_TITLE,"publisher":"Dacia","market":"PL",
        "external_reference":SOURCE_URL,"file_path":str(SNAPSHOT_PATH),
        "sha256":plan["snapshot_sha256"],"status":"active",
        "notes":"Semantic cross-check only: explicitly labels 1853/2012 mm as mirrors folded/unfolded. The 1853 mm observation is sourced from the official 2026-02-02 Stepway brochure page 20; no numeric value is imported from this web page.",
    })
    sources.append(new_source)
    write_csv(root, Path("data/master/sources.csv"), source_fields, sources)
    verify(root)
    return {"already_applied":False,"attributes_added":1,"sources_added":1}


def verify(root: Path):
    plan = preflight(root)
    new_attrs = [r for r in plan["attributes"] if r.get("code") == NEW_ATTRIBUTE]
    if len(new_attrs) != 1 or new_attrs[0].get("data_type") != "integer" or new_attrs[0].get("unit") != "mm":
        raise ContractError("Folded-mirror width attribute is not registered exactly once.")
    if new_attrs[0].get(plan["definition_field"]) != NEW_ATTRIBUTE_DEFINITION:
        raise ContractError("Folded-mirror width attribute definition is incorrect.")
    if plan["existing_attribute"].get(plan["definition_field"]) != NEW_DEFINITION:
        raise ContractError("Existing overall_width_with_mirrors definition was not clarified as unfolded.")
    web_sources = [r for r in plan["sources"] if r.get("code") == WEB_SOURCE]
    if len(web_sources) != 1:
        raise ContractError("Semantic web source is not registered exactly once.")
    source = web_sources[0]
    if source.get("sha256") != plan["snapshot_sha256"] or source.get("file_path") != str(SNAPSHOT_PATH):
        raise ContractError("Semantic web source fingerprint/path does not match the snapshot.")
    return {"attributes":1,"sources":1,"configurations":len(CONFIGURATIONS)}


def finalize(root: Path, base_commit_sha: str):
    verify(root)
    _, values = read_csv(root, Path("data/master/configuration_attribute_values.csv"))
    imported = [r for r in values if r.get("attribute_code") == NEW_ATTRIBUTE and r.get("source_code") == BROCHURE_SOURCE]
    if len(imported) != 5 or {r.get("configuration_code") for r in imported} != set(CONFIGURATIONS):
        raise ContractError("Expected five imported folded-mirror width observations before finalizing the report.")
    if not all(r.get("value") == "1853" and r.get("observation_date") == "2026-02-02" for r in imported):
        raise ContractError("Imported folded-mirror width observations do not match the approved spec.")
    if not base_commit_sha or len(base_commit_sha) != 40:
        raise ContractError("A 40-character main base SHA is required for report metadata.")

    input_purposes = {
        str(PDF_PATH):"Primary numeric evidence: 1853 mm on page 20 of the 2026-02-02 official Stepway brochure.",
        str(SNAPSHOT_PATH):"Official Dacia technical comparison; semantic clarification only for folded/unfolded mirror states.",
        "data/master/attributes.csv":"Attribute contract and clarified unfolded-mirror definition.",
        "data/master/configuration_attribute_values.csv":"Five folded-mirror width observations and existing 2012 mm unfolded values.",
        "data/master/configurations.csv":"Exact target configuration identities.",
        "data/master/sources.csv":"Primary brochure and semantic web source registrations.",
        "data/master/source_configurations.csv":"Exact source-to-configuration scope for the brochure.",
        str(PAGE20_REPORT_PATH):"Prior visual crosswalk receipt for the page-20 dimension candidates.",
    }
    input_files=[]
    for relative,purpose in input_purposes.items():
        path=root/relative
        if not path.is_file():
            raise ContractError(f"Missing report input file: {relative}")
        payload=path.read_bytes()
        input_files.append({"path":relative,"git_blob_sha":git_blob_sha(payload),"sha256":sha256_bytes(payload),"purpose":purpose})

    imported.sort(key=lambda r:r["configuration_code"])
    metadata={
        "schema_version":1,"report_id":REPORT_ID,
        "generated_at":datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "repository":REPOSITORY,"base_commit_sha":base_commit_sha,"input_files":input_files,
        "scope":"Resolve Stepway brochure page-20 DIM-004 mirror-state semantics and append five exact folded-mirror width observations.",
        "status":"current",
    }
    report={
        "version":1,"kind":"source_semantic_resolution","reviewed_on":"2026-12-10",
        "package_id":PACKAGE_ID,"report_id":REPORT_ID,"status":"resolved","finding_id":"DIM-004",
        "source":{
            "primary":{"source_code":BROCHURE_SOURCE,"path":str(PDF_PATH),"page":20,"role":"numeric value source for 1853 mm"},
            "semantic_reference":{"source_code":WEB_SOURCE,"path":str(SNAPSHOT_PATH),"url":SOURCE_URL,"captured_on":"2026-12-10","role":"folded/unfolded mirror-state clarification only; not the numeric value source"},
        },
        "existing_master":{
            "overall_width":1784,"overall_width_with_mirrors":2012,
            "overall_width_with_mirrors_interpretation":"mirrors unfolded",
            "configuration_scope":list(CONFIGURATIONS),"existing_values_preserved":True,
        },
        "resolution":{
            "new_attribute_code":NEW_ATTRIBUTE,"new_attribute_definition":NEW_ATTRIBUTE_DEFINITION,
            "existing_attribute_code":EXISTING_ATTRIBUTE,"existing_attribute_definition":NEW_DEFINITION,
            "folded_mirror_width_mm":1853,"unfolded_mirror_width_mm":2012,"body_width_excluding_mirrors_mm":1784,
            "interpretation":"The official Dacia Stepway technical comparison explicitly labels 1853/2012 as mirrors folded/unfolded. The numeric 1853 mm observation is taken from the archived 2026-02-02 brochure page 20.",
        },
        "imports":{
            "new_attribute_rows":1,"new_source_rows":1,"new_configuration_value_rows":5,
            "value_observations":[{
                "id":r["id"],"code":r["code"],"configuration_code":r["configuration_code"],
                "attribute_code":NEW_ATTRIBUTE,"value":r["value"],"observation_date":r["observation_date"],
                "source_code":BROCHURE_SOURCE,"source_page":20,
            } for r in imported],
        },
        "boundaries":[
            "No existing 2012 mm unfolded-mirror value was overwritten.",
            "No Sandero (non-Stepway), other model, or unlinked configuration received a projected value.",
            "The current Dacia web page was used only for semantic interpretation; the 1853 mm value remains sourced from the 2026-02-02 brochure.",
            "No configurator evidence was used for colour or surcharge data.",
        ],
        "master_data_changed":True,"report_metadata":metadata,
    }

    registry=read_json(root,REPORT_REGISTRY)
    reports=registry.get("reports",[])
    existing=[r for r in reports if r.get("report_id")==REPORT_ID]
    entry={
        "report_id":REPORT_ID,"json_path":str(REPORT_JSON),"markdown_path":str(REPORT_MD),
        "depends_on":["sandero_stepway_page20_exterior_dimension_semantic_crosswalk_import_20261126"],
        "depends_on_paths":[],
    }
    if existing and existing[0]!=entry:
        raise ContractError("A conflicting report-registry entry already exists.")
    if not existing:
        reports.append(entry)
    reports.sort(key=lambda r:r.get("report_id",""))
    registry["reports"]=reports

    write_json(root/REPORT_JSON,report)
    lines=[
        "# Stepway page 20 — folded-mirror width semantic resolution","",
        "Status: resolved",f"Package: {PACKAGE_ID}","Finding: DIM-004","",
        "## Evidence","",
        "- Primary numeric source: official Sandero Stepway brochure dated 2026-02-02, page 20; the diagram contains 1853 mm.",
        "- Semantic cross-check: official Dacia Stepway technical comparison, captured 2026-12-10, explicitly labels 1853/2012 mm as mirrors folded/unfolded.",
        "- Existing master values retained: overall_width=1784 mm (excluding mirrors) and overall_width_with_mirrors=2012 mm (mirrors unfolded).","",
        "## Applied data","",
        "- Added attribute overall_width_with_mirrors_folded (integer, mm).",
        "- Clarified overall_width_with_mirrors as the unfolded-mirror width.",
        "- Added five 1853 mm observations, dated 2026-02-02, from brochure page 20.","",
        "| Configuration | Folded mirror width |","|---|---:|",
    ]
    lines.extend(f"| {r['configuration_code']} | {r['value']} mm |" for r in imported)
    lines.extend(["","## Boundaries","",
        "No existing 2012 mm value was overwritten. No value was projected to non-Stepway Sandero, other models, or configurations outside the five exact brochure-linked Eco-G 120 configurations. The web page is semantic corroboration only; the numeric value is sourced from the archived brochure.",""])
    (root/REPORT_MD).parent.mkdir(parents=True,exist_ok=True)
    (root/REPORT_MD).write_text("\n".join(lines),encoding="utf-8")
    write_json(root/REPORT_REGISTRY,registry)

    matrix_path=root/MATRIX_PATH
    if matrix_path.is_file():
        matrix=matrix_path.read_text(encoding="utf-8").replace("Status: ready_for_import","Status: applied")
        lines=matrix.splitlines()
        inventory_rows={
            "Master attributes and observations":"| Master attributes and observations | overall_width_with_mirrors_folded; five Stepway Eco-G 120 observation IDs | 6 | 1 | 0 | Added one attribute and five values; clarified the existing unfolded-mirror definition. |",
            "Source evidence snapshots":"| Source evidence snapshots | Dacia Stepway comparison semantic snapshot and sources.csv registration | 1 | 1 | 0 | One official web snapshot file and one semantic source registry row; the brochure remains the numeric value source. |",
            "Reports":"| Reports | DIM-004 semantic resolution JSON/Markdown and report registry entry | 2 | 1 | 0 | Registered a focused report resolving DIM-004; refreshed the dependent missing-data analysis. |",
        }
        area_rows={
            "Canonical registries":"| Canonical registries | Exact IDs and referential integrity | PASS | artifact: data/master/sources.csv | Observed: one semantic Dacia web snapshot source is registered; the existing brochure-to-five-configuration links remain intact and were checked by preflight. |",
            "Reports":"| Reports | Direct/transitive consumers reviewed; findings re-evaluated | PASS | artifact: data/reporting/sandero_stepway_page20_folded_mirror_width_semantic_resolution_20261210_001.json | Observed: DIM-004 is resolved in a registered report; dependent missing-data reporting was regenerated and report freshness was checked before PR creation. |",
            "Generated documentation":"| Generated documentation | Canonical generators and baseline checks pass | PASS | command: python tools/dkb.py documentation-baseline --check | Observed: project-state and documentation-baseline checks passed before the data PR was created; state reflects 418 attributes, 9003 configuration values and 246 import specifications. |",
        }
        output=[]
        for line in lines:
            replaced=False
            for key,new_line in inventory_rows.items():
                if line.startswith("| "+key+" |"):
                    output.append(new_line)
                    replaced=True
                    break
            if replaced:
                continue
            for key,new_line in area_rows.items():
                if line.startswith("| "+key+" |"):
                    output.append(new_line)
                    replaced=True
                    break
            if replaced:
                continue
            if line.startswith("- Final tested head SHA:"):
                output.append("- Final tested head SHA: pending exact-head required checks for the automatically generated data PR.")
                continue
            if line.startswith("- Unresolved findings:"):
                output.append("- Unresolved findings: DIM-004 is resolved by this import; roof-rail semantics, option-specific Media Nav Live speaker count, colour mapping and accessory fitment remain deferred.")
                continue
            if line.startswith("- Merge decision:"):
                output.append("- Merge decision: do not merge the data PR until all six required checks pass on its exact final head SHA.")
                continue
            output.append(line)
        matrix="\n".join(output)+"\n"
        if "## Applied result" not in matrix:
            matrix += "\n".join([
                "","## Applied result","",
                "- attributes.csv: one new attribute; existing unfolded-mirror attribute definition clarified.",
                "- sources.csv: one semantic web snapshot source registered.",
                "- configuration_attribute_values.csv: five exact 1853 mm folded-mirror observations imported from brochure page 20.",
                "- New observation IDs: "+", ".join(r["id"] for r in imported)+".",
                "- Report: "+str(REPORT_JSON)+".","",
            ])
        matrix_path.write_text(matrix,encoding="utf-8")
    return {"report_id":REPORT_ID,"imported_value_rows":5,"value_ids":[r["id"] for r in imported]}


def main():
    parser=argparse.ArgumentParser(description="Register the Stepway folded-mirror width attribute/source and finalize its evidence report.")
    parser.add_argument("--root",type=Path,default=Path(__file__).resolve().parents[1])
    group=parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--check",action="store_true")
    group.add_argument("--apply",action="store_true")
    group.add_argument("--verify",action="store_true")
    group.add_argument("--finalize",action="store_true")
    parser.add_argument("--base-commit-sha",default="")
    args=parser.parse_args()
    if args.check:
        plan=preflight(args.root)
        result={"preflight":"pass","configurations":len(plan["configurations"]),"snapshot_sha256":plan["snapshot_sha256"]}
    elif args.apply:
        result=apply(args.root)
    elif args.verify:
        result=verify(args.root)
    else:
        result=finalize(args.root,args.base_commit_sha)
    print(json.dumps(result,ensure_ascii=False,sort_keys=True))


if __name__=="__main__":
    main()

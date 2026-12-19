#!/usr/bin/env python3
"""Import source-backed Jogger wireless-charging availability from the 2025 brochure."""
from __future__ import annotations
import argparse, csv, hashlib, os, sys, tempfile, json
from collections import Counter
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

try:
    from configuration_lifecycle import is_available_on_source_date
except ModuleNotFoundError:  # package import in tests
    from tools.configuration_lifecycle import is_available_on_source_date

ROOT = Path(__file__).resolve().parents[1]
MASTER = ROOT / "data" / "master"
SOURCE_CODE = "src_pl_jogger_brochure_20251217"
SOURCE_SHA = "eb4d44436c314d7e38d018af68e7475f03122a27f1e3f30e768f60432d338dd6"
SOURCE_PATH = ROOT / "PDF" / "Broszury" / "DACIA JOGGER broszura 20251217.pdf"
SPEC_PATH = ROOT / "data" / "imports" / "brochure_technical_values" / "jogger-wireless-charging-20251217.json"
OUTPUT = MASTER / "configuration_attribute_availability.csv"
FIELDS = ("id", "code", "configuration_code", "attribute_code", "availability_status", "observation_date", "source_code", "notes")
EXPECTED_COUNTS = {"standard": 14, "unknown": 8}

class ContractError(RuntimeError): pass

def ensure(condition: bool, message: str) -> None:
    if not condition: raise ContractError(message)

def read_rows(path: Path) -> list[dict[str, str]]:
    try:
        with path.open(encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            ensure(reader.fieldnames is not None, f"missing CSV header: {path}")
            return list(reader)
    except (OSError, UnicodeDecodeError, csv.Error) as exc:
        raise ContractError(f"cannot read {path}: {exc}") from exc

def write_rows_atomic(path: Path, fields: Sequence[str], rows: Iterable[Mapping[str, str]]) -> None:
    descriptor, temporary = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
            writer.writeheader(); writer.writerows(rows); handle.flush(); os.fsync(handle.fileno())
        os.replace(temporary, path)
    except BaseException:
        try: os.unlink(temporary)
        except FileNotFoundError: pass
        raise

def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""): digest.update(chunk)
    return digest.hexdigest()

def load_spec() -> dict[str, Any]:
    payload = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    ensure(payload.get("version") == 1 and payload.get("kind") == "jogger_wireless_charging_availability", "spec identity differs")
    ensure(payload.get("reviewed_on") == "2026-12-18" and payload.get("observation_date") == "2025-12-17", "spec dates differ")
    ensure(payload.get("source_code") == SOURCE_CODE and payload.get("source_sha256") == SOURCE_SHA, "source identity differs")
    ensure(payload.get("attribute_code") == "wireless_charging" and payload.get("id_start") == 11099, "attribute or ID contract differs")
    items = payload.get("configurations")
    ensure(isinstance(items, list) and len(items) == 22, "expected 22 configurations")
    ensure(len({x.get("code") for x in items}) == 22, "configuration codes are blank or duplicated")
    ensure(dict(Counter(x.get("status") for x in items)) == EXPECTED_COUNTS, "status distribution differs")
    ensure(all(x.get("grade") in {"essential","expression","extreme","journey"} for x in items), "unknown grade")
    ensure(all(x.get("page") == {"essential":14,"expression":15,"extreme":16,"journey":17}[x["grade"]] for x in items), "grade/page mapping differs")
    ensure(payload.get("evidence_candidates") == [
        {"candidate_id":"afc700112fd56420d40f1d1d6b02a149e312a4c4e5253e445bf376efb402f61f","page":16,"exact_text":"– Ładowarka bezprzewodowa"},
        {"candidate_id":"ff842135e08ddba1bbc2e6a2bcfc999de9a740955cc0c2cef553d098ae2f6aa1","page":17,"exact_text":"– Bezprzewodowa ładowarka do"}], "candidate anchors differ")
    return payload

def verify_source() -> None:
    source = {r["code"]:r for r in read_rows(MASTER / "sources.csv")}.get(SOURCE_CODE)
    ensure(source is not None and source.get("status") == "active", "active source missing")
    ensure((source.get("source_type"),source.get("publisher"),source.get("market")) == ("brochure_pdf","Dacia","PL"), "source type/publisher/market differs")
    ensure(source.get("document_date") == "2025-12-17" and source.get("file_path") == "PDF/Broszury/DACIA JOGGER broszura 20251217.pdf", "source date/path differs")
    ensure(source.get("sha256") == SOURCE_SHA, "source registry hash differs")
    ensure(SOURCE_PATH.is_file() and file_sha256(SOURCE_PATH) == SOURCE_SHA, "archived brochure SHA-256 differs")

def verify_references(spec: Mapping[str, Any]) -> None:
    attributes = {r["code"]:r for r in read_rows(MASTER / "attributes.csv")}
    attribute = attributes.get("wireless_charging")
    ensure(attribute is not None and attribute.get("status") == "active" and attribute.get("data_type") == "boolean", "active canonical wireless_charging boolean missing")
    configurations = {r["code"]:r for r in read_rows(MASTER / "configurations.csv")}
    links = {(r.get("source_code",""),r.get("configuration_code",""),r.get("relationship","")) for r in read_rows(MASTER / "source_configurations.csv")}
    for item in spec["configurations"]:
        code=item["code"]
        ensure(
            code in configurations and is_available_on_source_date(configurations[code], "2025-12-17"),
            f"configuration was not available on the brochure date: {code}",
        )
        ensure((SOURCE_CODE,code,"brochure_technical_data_for") in links, f"source relationship missing: {code}")
    active_statuses={r["code"] for r in read_rows(MASTER / "enums" / "equipment_availability_statuses.csv") if r.get("status")=="active"}
    ensure({"standard","unknown"} <= active_statuses, "standard/unknown statuses are not active")

def expected_rows(spec: Mapping[str, Any]) -> list[dict[str,str]]:
    result=[]
    for offset,item in enumerate(spec["configurations"]):
        grade=str(item["grade"]).capitalize(); page=int(item["page"]); status=str(item["status"])
        if status=="standard":
            note=f"Official Dacia Jogger brochure, printed page {page}, {grade} equipment list: wireless charging is explicitly listed as standard equipment."
        else:
            note=f"Official Dacia Jogger brochure, printed page {page}, {grade} equipment list: wireless charging is not stated; omission is not evidence of unavailability, so status remains unknown pending explicit evidence."
        result.append({"id":str(int(spec["id_start"])+offset),"code":f'{item["code"]}_wireless_charging_20251217',"configuration_code":str(item["code"]),"attribute_code":"wireless_charging","availability_status":status,"observation_date":str(spec["observation_date"]),"source_code":SOURCE_CODE,"notes":note})
    ensure(len(result)==22 and [int(r["id"]) for r in result]==list(range(11099,11121)), "generated rows or IDs differ")
    ensure(dict(Counter(r["availability_status"] for r in result))==EXPECTED_COUNTS, "generated status distribution differs")
    return result

def plan(expected: Sequence[Mapping[str,str]]) -> tuple[list[dict[str,str]],list[dict[str,str]]]:
    with OUTPUT.open(encoding="utf-8-sig",newline="") as handle:
        reader=csv.DictReader(handle); ensure(tuple(reader.fieldnames or ())==FIELDS,"availability CSV header differs"); current=list(reader)
    by_code={r["code"]:r for r in current}; by_id={r["id"]:r for r in current}
    identities={(r["configuration_code"],r["attribute_code"],r["observation_date"]) for r in current}
    missing=[]; existing=[]
    for item in expected:
        row=dict(item)
        match=by_code.get(row["code"])
        if match is not None:
            ensure(match==row,f'existing row differs: {row["code"]}'); existing.append(row); continue
        ensure(row["id"] not in by_id,f'ID already used: {row["id"]}')
        identity=(row["configuration_code"],row["attribute_code"],row["observation_date"])
        ensure(identity not in identities,f"duplicate observation identity: {identity}")
        missing.append(row)
    return missing,existing

def apply(expected: Sequence[Mapping[str,str]]) -> None:
    missing,_=plan(expected)
    if not missing: print("Jogger wireless-charging availability is already current."); return
    with OUTPUT.open(encoding="utf-8-sig",newline="") as handle: current=list(csv.DictReader(handle))
    maximum_id=max(int(r["id"]) for r in current)
    ensure(maximum_id==11098,f"expected availability max ID 11098, found {maximum_id}")
    current.extend({"id":r["id"],**{k:r[k] for k in FIELDS[1:]}} for r in missing)
    write_rows_atomic(OUTPUT,FIELDS,current)
    print(f"Imported {len(missing)} Jogger wireless-charging availability rows.")

def verify_package(expected: Sequence[Mapping[str,str]]) -> None:
    missing,existing=plan(expected)
    ensure(not missing and len(existing)==22,"exact 22-row package is not fully present")
    ensure([int(r["id"]) for r in existing]==list(range(11099,11121)),"stored ID range differs")
    ensure(dict(Counter(r["availability_status"] for r in existing))==EXPECTED_COUNTS,"stored status distribution differs")
    ensure(not any(r["availability_status"]=="not_available" for r in existing),"absence was incorrectly converted to not_available")

def main() -> int:
    parser=argparse.ArgumentParser(); mode=parser.add_mutually_exclusive_group(required=True); mode.add_argument("--apply",action="store_true"); mode.add_argument("--check",action="store_true"); args=parser.parse_args()
    try:
        spec=load_spec(); verify_source(); verify_references(spec); expected=expected_rows(spec)
        if args.apply: apply(expected)
        verify_package(expected)
        print("Jogger wireless charging: PASS (14 standard, 8 unknown; no unavailable inference)")
        return 0
    except (ContractError,OSError,ValueError) as exc:
        print(f"ERROR: {exc}",file=sys.stderr); return 1

if __name__=="__main__": raise SystemExit(main())

#!/usr/bin/env python3
"""Guarded bulk import of Jogger brochure page 14–17 residual facts."""
from __future__ import annotations
import argparse, csv, hashlib, json, os, sys, tempfile
from collections import Counter
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

ROOT=Path(__file__).resolve().parents[1]
MASTER=ROOT/"data"/"master"
SOURCE_CODE="src_pl_jogger_brochure_20251217"
SOURCE_SHA="eb4d44436c314d7e38d018af68e7475f03122a27f1e3f30e768f60432d338dd6"
SOURCE_PATH=ROOT/"PDF"/"Broszury"/"DACIA JOGGER broszura 20251217.pdf"
SPEC_PATH=ROOT/"data"/"imports"/"brochure_technical_values"/"jogger-page14-17-residual-20251217.json"
AVAIL=MASTER/"configuration_attribute_availability.csv"
VALUES=MASTER/"configuration_attribute_values.csv"
AVAIL_FIELDS=("id","code","configuration_code","attribute_code","availability_status","observation_date","source_code","notes")
VALUE_FIELDS=("id","code","configuration_code","attribute_code","fuel_type_code","gear_number","value","observation_date","source_code","notes")

class ContractError(RuntimeError): pass
def ensure(ok: bool,msg: str)->None:
    if not ok: raise ContractError(msg)
def read_rows(path: Path)->list[dict[str,str]]:
    with path.open(encoding="utf-8-sig",newline="") as h:
        r=csv.DictReader(h); ensure(r.fieldnames is not None,f"missing header: {path}"); return list(r)
def sha256(path: Path)->str:
    d=hashlib.sha256()
    with path.open("rb") as h:
        for chunk in iter(lambda:h.read(1024*1024),b""): d.update(chunk)
    return d.hexdigest()
def write_atomic(path: Path,fields: Sequence[str],rows: Iterable[Mapping[str,str]])->None:
    fd,tmp=tempfile.mkstemp(prefix=f".{path.name}.",suffix=".tmp",dir=path.parent)
    try:
        with os.fdopen(fd,"w",encoding="utf-8",newline="") as h:
            w=csv.DictWriter(h,fieldnames=fields,lineterminator="\n"); w.writeheader(); w.writerows(rows); h.flush(); os.fsync(h.fileno())
        os.replace(tmp,path)
    except BaseException:
        try: os.unlink(tmp)
        except FileNotFoundError: pass
        raise
def load_spec()->dict[str,Any]:
    s=json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    ensure(s.get("version")==1 and s.get("kind")=="jogger_page14_17_residual_master_import","spec identity differs")
    ensure(s.get("source_code")==SOURCE_CODE and s.get("source_sha256")==SOURCE_SHA,"source identity differs")
    ensure(s.get("observation_date")=="2025-12-17" and s.get("reviewed_on")=="2026-12-18","spec dates differ")
    ensure(len(s.get("availability",[]))==5 and len(s.get("technical_values",[]))==1,"expected two availability attributes and one technical attribute")
    expected={"cargo_cover":22,"front_12v_socket":22,"spare_wheel_type":22,"roof_rails":22,"modular_roof_rails":22}
    for item in s["availability"]:
        ensure(len(item["configurations"])==expected.get(item["attribute_code"]),f'wrong scope for {item["attribute_code"]}')
    t=s["technical_values"][0]
    ensure(t["attribute_code"]=="third_row_folding" and len(t["configurations"])==11 and len(t["not_applicable_configurations"])==11,"third-row scope differs")
    ensure(len(s.get("evidence_candidates",[]))==11,"source evidence anchors missing")
    return s
def verify_source()->None:
    source={r["code"]:r for r in read_rows(MASTER/"sources.csv")}.get(SOURCE_CODE)
    ensure(source is not None and source.get("status")=="active","active source missing")
    ensure(source.get("sha256")==SOURCE_SHA and source.get("document_date")=="2025-12-17","source registry identity differs")
    ensure(source.get("file_path")=="PDF/Broszury/DACIA JOGGER broszura 20251217.pdf","source path differs")
    ensure(SOURCE_PATH.is_file() and sha256(SOURCE_PATH)==SOURCE_SHA,"archived brochure SHA differs")
def verify_references(s: Mapping[str,Any])->None:
    attrs={r["code"]:r for r in read_rows(MASTER/"attributes.csv")}
    for code,kind in (("cargo_cover","boolean"),("front_12v_socket","boolean"),("spare_wheel_type","string"),("roof_rails","boolean"),("modular_roof_rails","boolean"),("third_row_folding","string")):
        ensure(code in attrs and attrs[code].get("status")=="active" and attrs[code].get("data_type")==kind,f"active canonical attribute missing or wrong type: {code}")
    ensure(attrs["front_12v_socket"].get("category")=="Electric System","front 12 V socket must remain separate from boot socket")
    configs={r["code"]:r for r in read_rows(MASTER/"configurations.csv")}
    links={(r.get("source_code",""),r.get("configuration_code",""),r.get("relationship","")) for r in read_rows(MASTER/"source_configurations.csv")}
    all_codes={x["code"] for item in s["availability"] for x in item["configurations"]}
    all_codes.update(s["technical_values"][0]["configurations"]); all_codes.update(s["technical_values"][0]["not_applicable_configurations"])
    ensure(len(all_codes)==22,"configuration crosswalk must cover all 22 configurations")
    for code in all_codes:
        ensure(code in configs and configs[code].get("status")=="active",f"active configuration missing: {code}")
        ensure((SOURCE_CODE,code,"brochure_technical_data_for") in links,f"source link missing: {code}")
    statuses={r["code"] for r in read_rows(MASTER/"enums"/"equipment_availability_statuses.csv") if r.get("status")=="active"}
    ensure({"standard","optional","not_available","unknown"}<=statuses,"required availability statuses are not active")
def expected_availability(s: Mapping[str,Any])->list[dict[str,str]]:
    out=[]
    for group in s["availability"]:
        attr=group["attribute_code"]
        for offset,item in enumerate(group["configurations"]):
            code=item["code"]; status=item["status"]; page=int(item["page"]); grade=code.split("_")[1]
            if attr=="front_12v_socket":
                note="Official Dacia Jogger brochure, printed page 14, Essential equipment list: one 12 V socket is stated at the front; the Essential base equipment is inherited by Expression (page 15), Extreme (page 16) and Journey (page 17). This is distinct from a luggage-compartment 12 V socket."
            elif attr=="roof_rails":
                note="Official Dacia Jogger brochure, printed page 14, Essential equipment list: roof rails are standard; inherited by Expression, Extreme and Journey."
            elif attr=="modular_roof_rails":
                note=("Official Dacia Jogger brochure, printed page 15, Expression equipment list: modular roof rails are standard; inherited by Extreme and Journey." if status=="standard" else "Official Dacia Jogger brochure, printed page 14, Essential equipment list names roof rails but does not state that they are modular; status remains unknown for the distinct modular_roof_rails attribute.")
            elif attr=="spare_wheel_type":
                note=f"Official Dacia Jogger brochure, printed page {page}, optional equipment list: spare wheel and jack are offered; the footnote states that the spare wheel replaces the tyre repair kit. Exact spare-wheel type is not stated, so no type value is inferred."
            elif status=="standard":
                note="Official Dacia Jogger brochure, printed page 14, Essential equipment list: luggage-compartment cover is listed for five-seat versions; carried forward to Expression, Extreme and Journey through trim inheritance."
            elif status=="not_available":
                note="Official Dacia Jogger brochure, printed page 14, Essential equipment list: luggage-compartment cover is explicitly restricted to the five-seat version; the seven-seat Essential configuration is excluded."
            elif status=="optional":
                note="Official Dacia Jogger brochure, printed page 15, Expression optional-equipment list: luggage-compartment cover is offered for the seven-seat version; recorded as optional."
            else:
                note=f"Official Dacia Jogger brochure, printed page {page}, {grade} seven-seat equipment list: cargo-cover availability is not stated; no unavailable state is inferred, so status remains unknown pending explicit evidence."
            start=int(group["id_start"])
            out.append({"id":str(start+offset),"code":f"{code}_{attr}_20251217","configuration_code":code,"attribute_code":attr,"availability_status":status,"observation_date":s["observation_date"],"source_code":SOURCE_CODE,"notes":note})
    ensure(len(out)==110,"expected 110 availability rows")
    counts=Counter((r["attribute_code"],r["availability_status"]) for r in out)
    ensure(counts==Counter({("cargo_cover","standard"):11,("cargo_cover","optional"):3,("cargo_cover","not_available"):1,("cargo_cover","unknown"):7,("front_12v_socket","standard"):22,("spare_wheel_type","optional"):22,("roof_rails","standard"):22,("modular_roof_rails","standard"):20,("modular_roof_rails","unknown"):2}),f"availability distribution differs: {counts}")
    ensure([int(r["id"]) for r in out]==list(range(11121,11231)),"availability IDs differ")
    return out
def expected_values(s: Mapping[str,Any])->list[dict[str,str]]:
    t=s["technical_values"][0]; out=[]
    for offset,code in enumerate(t["configurations"]):
        out.append({"id":str(int(t["id_start"])+offset),"code":f'{code}_third_row_folding_20251217',"configuration_code":code,"attribute_code":"third_row_folding","fuel_type_code":"","gear_number":"","value":t["value"],"observation_date":s["observation_date"],"source_code":SOURCE_CODE,"notes":"Official Dacia Jogger brochure, printed page 14: two independently folding and removable seats in the third row for seven-seat configurations; inherited by Expression, Extreme and Journey."})
    ensure(len(out)==11 and [int(r["id"]) for r in out]==list(range(9119,9130)),"technical value IDs/scope differ")
    return out
def plan(path: Path,fields: Sequence[str],expected: Sequence[Mapping[str,str]])->tuple[list[dict[str,str]],list[dict[str,str]]]:
    with path.open(encoding="utf-8-sig",newline="") as h:
        reader=csv.DictReader(h); ensure(tuple(reader.fieldnames or ())==tuple(fields),f"CSV header differs: {path}"); current=list(reader)
    by_code={r["code"]:r for r in current}; by_id={r["id"]:r for r in current}
    identity_keys=("configuration_code","attribute_code","observation_date") if path==AVAIL else ("configuration_code","attribute_code","fuel_type_code","gear_number","observation_date")
    identities={tuple(r.get(k,"") for k in identity_keys) for r in current}
    missing=[]; existing=[]
    for item in expected:
        row=dict(item); match=by_code.get(row["code"])
        if match is not None: ensure(match==row,f'existing row differs: {row["code"]}'); existing.append(row); continue
        ensure(row["id"] not in by_id,f'ID already used: {row["id"]}')
        identity=tuple(row.get(k,"") for k in identity_keys); ensure(identity not in identities,f"duplicate observation identity: {identity}")
        missing.append(row)
    return missing,existing
def apply(s: Mapping[str,Any])->None:
    av_expected=expected_availability(s); val_expected=expected_values(s)
    av_missing,_=plan(AVAIL,AVAIL_FIELDS,av_expected); val_missing,_=plan(VALUES,VALUE_FIELDS,val_expected)
    if av_missing:
        av_current=read_rows(AVAIL); ensure(max(int(r["id"]) for r in av_current)==11120,"availability max ID changed; stop for reconciliation")
        av_current.extend(av_missing); write_atomic(AVAIL,AVAIL_FIELDS,av_current)
    if val_missing:
        val_current=read_rows(VALUES); ensure(max(int(r["id"]) for r in val_current)==9118,"configuration-value max ID changed; stop for reconciliation")
        val_current.extend(val_missing); write_atomic(VALUES,VALUE_FIELDS,val_current)
    print(f"Imported {len(av_missing)} availability and {len(val_missing)} technical value rows.")
def verify_package(s: Mapping[str,Any])->None:
    av_missing,av_existing=plan(AVAIL,AVAIL_FIELDS,expected_availability(s))
    val_missing,val_existing=plan(VALUES,VALUE_FIELDS,expected_values(s))
    ensure(not av_missing and len(av_existing)==110,"110 availability observations not fully present")
    ensure(not val_missing and len(val_existing)==11,"11 third-row technical values not fully present")
def main()->int:
    parser=argparse.ArgumentParser(); group=parser.add_mutually_exclusive_group(required=True); group.add_argument("--apply",action="store_true"); group.add_argument("--check",action="store_true"); args=parser.parse_args()
    try:
        s=load_spec(); verify_source(); verify_references(s)
        if args.apply: apply(s)
        verify_package(s); print("Jogger pages 14–17 residual import: PASS (110 availability + 11 technical rows)"); return 0
    except (ContractError,OSError,ValueError) as exc:
        print(f"ERROR: {exc}",file=sys.stderr); return 1
if __name__=="__main__": raise SystemExit(main())

#!/usr/bin/env python3
"""Build deterministic Sandero MY26 catalogue price history from canonical records."""
from __future__ import annotations
import argparse, csv, hashlib, json
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MASTER = ROOT / "data" / "master"
SPEC = ROOT / "project" / "sources" / "sandero_stepway_price_my26_20261102_import_spec.json"
DEFAULT_JSON = ROOT / "reports" / "price_history" / "sandero_stepway_catalogue_price_history_2026.json"
DEFAULT_MD = ROOT / "reports" / "price_history" / "sandero_stepway_catalogue_price_history_2026.md"
OLD = "src_pl_sandero_stepway_price_my26_20260811"
NEW = "src_pl_sandero_stepway_price_my26_20261102"
REVIEW_SPEC = ROOT / "project" / "sources" / "sandero_stepway_catalogue_price_history_review.json"

INPUT_PATHS = (
    "data/master/configuration_prices.csv",
    "data/master/sources.csv",
    "project/sources/sandero_stepway_price_my26_20261102_import_spec.json",
    "project/sources/sandero_stepway_price_my26_20260811_full_extract.json",
    "data/reporting/sandero_stepway_price_list_20261001_reconciliation_001.json",
    "project/sources/sandero_stepway_catalogue_price_history_review.json",
)

def input_provenance():
    """Fingerprint the exact bytes used to build the report."""
    result = []
    for relative in INPUT_PATHS:
        data = (ROOT / relative).read_bytes()
        blob_header = f"blob {len(data)}\0".encode("ascii")
        result.append({
            "path": relative,
            "git_blob_sha": hashlib.sha1(blob_header + data).hexdigest(),
            "sha256": hashlib.sha256(data).hexdigest(),
        })
    return result

class HistoryError(RuntimeError):
    pass

def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def build_history():
    prices = read_csv(MASTER / "configuration_prices.csv")
    sources = {r["code"]: r for r in read_csv(MASTER / "sources.csv")}
    spec = json.loads(SPEC.read_text(encoding="utf-8"))
    review = json.loads(REVIEW_SPEC.read_text(encoding="utf-8"))
    required_review_fields = {
        "schema_version", "report_id", "generated_at", "reviewed_on",
        "repository", "base_commit_sha", "scope", "status", "review_note",
        "source_registrations",
    }
    if set(review) != required_review_fields or review["schema_version"] != 1:
        raise HistoryError("Price-history review record has an invalid schema")
    if review["report_id"] != "sandero_stepway_catalogue_price_history_2026":
        raise HistoryError("Price-history review record has an unexpected report ID")
    if review["repository"] != "xbodzio7/Dacia-Knowledge-Base":
        raise HistoryError("Price-history review record has an unexpected repository")
    if review["status"] not in {"current", "needs_review"}:
        raise HistoryError("Price-history review record has an invalid status")
    report_metadata = {
        key: review[key]
        for key in (
            "schema_version", "report_id", "generated_at", "reviewed_on",
            "repository", "base_commit_sha", "scope", "status", "review_note",
        )
    }
    report_metadata["input_files"] = input_provenance()
    reviewed_registrations = review["source_registrations"]
    if set(reviewed_registrations) != {OLD, NEW}:
        raise HistoryError("Review record must cover exactly the two Sandero price sources")
    for code, date in ((OLD, "2026-08-11"), (NEW, "2026-11-02")):
        source = sources.get(code)
        expected = reviewed_registrations[code]
        actual = {
            field: source.get(field) if source else None
            for field in ("document_date", "market", "status", "sha256", "external_reference")
        }
        if actual != expected:
            raise HistoryError("Reviewed Sandero source registration changed: " + code)
        if (source is None or source["document_date"] != date or source["market"] != "PL"
                or source["status"] != "active" or not source["sha256"]
                or not source["external_reference"]):
            raise HistoryError("Missing or mismatched source registration: " + code)

    def select(code):
        rows = [r for r in prices if r["source_code"] == code and r["market"] == "PL"
                and r["price_type"] == "catalog_gross" and r["currency_code"] == "PLN"]
        result = {}
        for row in rows:
            key = row["configuration_code"]
            if key in result:
                raise HistoryError("Duplicate price observation: " + key)
            if row["price_date"] != sources[code]["document_date"]:
                raise HistoryError("Price date does not match its registered source: " + key)
            try:
                amount = int(row["amount"])
            except (TypeError, ValueError) as exc:
                raise HistoryError("Invalid catalogue price amount: " + key) from exc
            if amount <= 0:
                raise HistoryError("Catalogue price must be positive: " + key)
            result[key] = row
        return result

    previous, current = select(OLD), select(NEW)
    unchanged = {r["configuration_code"]: int(r["amount"]) for r in spec["unchanged_price_confirmations"]}
    if len(previous) != 19 or len(current) != 15 or len(unchanged) != 4:
        raise HistoryError("Unexpected source coverage: expected 19 previous, 15 current and 4 unchanged")
    if set(current) & set(unchanged) or set(previous) != set(current) | set(unchanged):
        raise HistoryError("Changed and unchanged configurations do not reconcile exactly")
    for key, amount in unchanged.items():
        if key not in previous or amount != int(previous[key]["amount"]):
            raise HistoryError("Unchanged confirmation does not match the previous price: " + key)
    new_values = {k: int(v["amount"]) for k, v in current.items()} | unchanged
    events = []
    for config in sorted(previous):
        old = int(previous[config]["amount"])
        new = new_values[config]
        delta = new - old
        if delta not in (0, 500):
            raise HistoryError(f"Unexpected price delta for {config}: {delta}")
        pct = (Decimal(delta) * 100 / Decimal(old)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        events.append({
            "event_id": f"sandero_catalog_price_{config}_20260811_20261102",
            "change_type": "catalogue_price", "market": "PL", "model_year": "MY26",
            "configuration_code": config, "price_type": "catalog_gross", "currency": "PLN",
            "previous_source_code": OLD, "current_source_code": NEW,
            "previous_document_date": sources[OLD]["document_date"],
            "current_document_date": sources[NEW]["document_date"],
            "previous_effective_date": previous[config]["price_date"],
            "current_effective_date": sources[NEW]["document_date"],
            "previous_value": old, "current_value": new, "delta_value": delta,
            "delta_percent": str(pct), "disposition": "unchanged" if delta == 0 else "changed",
            "previous_evidence": "catalogue price matrix, printed page 1",
            "current_evidence": "catalogue price matrix, printed page 1",
            "current_master_observation_code": current[config]["code"] if config in current else None,
            "notes": ("Current value explicitly confirmed unchanged; no duplicate master price observation created."
                      if config not in current else "Both values are explicit dated master observations.")
        })
    if sum(e["disposition"] == "changed" for e in events) != 15 or sum(e["disposition"] == "unchanged" for e in events) != 4:
        raise HistoryError("Expected 15 increases and four unchanged confirmations")
    return {
        "schema_version": "1.0.0",
        "report_id": "sandero_stepway_catalogue_price_history_2026",
        "report_metadata": report_metadata,
        "generated_from": ["data/master/configuration_prices.csv", "data/master/sources.csv",
                           "project/sources/sandero_stepway_price_my26_20261102_import_spec.json"],
        "scope": {
            "market": "PL", "model_year": "MY26", "models": ["Sandero", "Sandero Stepway"],
            "price_type": "catalog_gross", "currency": "PLN",
            "comparison_pair": {"previous_source_code": OLD, "current_source_code": NEW,
                                "previous_effective_date": "2026-08-11", "current_effective_date": "2026-11-02"},
            "coverage": {"previous_configurations": 19, "current_changed_observations": 15,
                         "current_unchanged_confirmations": 4, "comparable_configurations": 19,
                         "changed": 15, "unchanged": 4, "not_comparable": 0},
            "limitations": [
                "This MVP compares the complete 2026-08-11 and 2026-11-02 price pair only.",
                "The 2026-10-01 cennik is documentary reconciliation evidence; unchanged prices were not duplicated in master data.",
                "2026-07-03 records have split/partial source coverage and are not a complete baseline for all 19 configurations.",
                "Promotions, financing, leasing, accessories and dealer offers are excluded.",
                "Missing later rows are not interpreted as removals; four unchanged prices have explicit source-review confirmations."
            ]
        },
        "sources": [
            {"source_code": OLD, "document_date": sources[OLD]["document_date"],
             "role": "previous_complete_price_baseline",
             "external_reference": sources[OLD]["external_reference"], "sha256": sources[OLD]["sha256"],
             "evidence": "catalogue price matrix, printed page 1"},
            {"source_code": NEW, "document_date": "2026-11-02", "role": "current_price_and_unchanged_confirmations",
             "external_reference": sources[NEW]["external_reference"], "sha256": sources[NEW]["sha256"],
             "evidence": "catalogue price matrix, printed page 1"}
        ],
        "events": events
    }

def render_markdown(data):
    c = data["scope"]["coverage"]
    lines = [
        "# Sandero / Sandero Stepway — historia cen katalogowych MY26", "",
        f"Report ID: {data['report_metadata']['report_id']}",
        f"Generated: {data['report_metadata']['generated_at']}",
        f"Analysed commit: {data['report_metadata']['base_commit_sha']}",
        f"Status: {data['report_metadata']['status']}",
        f"Scope: {data['report_metadata']['scope']}",
        f"Review note: {data['report_metadata']['review_note']}", "",
        "**Rynek:** Polska · **Porównanie:** 11.08.2026 → 02.11.2026 · **Waluta:** PLN brutto", "",
        "## Podsumowanie", "",
        f"- Porównywalne konfiguracje: **{c['comparable_configurations']}**",
        f"- Podwyżki: **{c['changed']}** (każda o 500 PLN)",
        f"- Ceny bez zmian: **{c['unchanged']}**",
        "- Zmiany usunięcia/wycofania ceny: **0** — brak podstaw do takiego wniosku.", "",
        "## Zmiany według konfiguracji", "",
        "| Konfiguracja | 11.08.2026 | 02.11.2026 | Zmiana | Zmiana % | Status |",
        "|---|---:|---:|---:|---:|---|"
    ]
    for e in data["events"]:
        pct = f"{e['delta_percent']}%"
        status = "bez zmian" if e["disposition"] == "unchanged" else "podwyżka"
        lines.append(f"| {e['configuration_code']} | {e['previous_value']} | {e['current_value']} | {e['delta_value']:+} | {pct} | {status} |")
    lines += [
        "", "## Źródła i ograniczenia", "",
        "- Poprzedni cennik: 11.08.2026, oficjalny cennik Dacia Polska, strona drukowana 1.",
        "- Bieżący cennik: 02.11.2026, oficjalny cennik Dacia Polska, strona drukowana 1.",
        "- Cztery ceny Hybrid 155 potwierdzono jako niezmienione; nie utworzono dla nich dodatkowych rekordów master.",
        "- Cennik 01.10.2026 jest dowodem przeglądu dokumentu; nie dodano powielonych obserwacji cen.",
        "- Rekordy 03.07.2026 mają niejednorodny zakres źródeł i nie stanowią kompletnej bazy dla 19 konfiguracji.",
        "- Promocje, finansowanie, leasing, akcesoria i ceny dealerskie są poza zakresem.", "",
        "Raport jest warstwą pochodną; dane źródłowe pozostają w rejestrze źródeł i configuration_prices.csv.", ""
    ]
    return "\n".join(lines)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--json", type=Path, default=DEFAULT_JSON)
    p.add_argument("--markdown", type=Path, default=DEFAULT_MD)
    p.add_argument("--check", action="store_true")
    a = p.parse_args()
    data = build_history()
    j = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    m = render_markdown(data)
    if a.check:
        if not a.json.exists() or a.json.read_text(encoding="utf-8") != j:
            raise HistoryError("JSON history report is missing or stale")
        if not a.markdown.exists() or a.markdown.read_text(encoding="utf-8") != m:
            raise HistoryError("Markdown history report is missing or stale")
        print("Sandero catalogue price history: PASS")
    else:
        a.json.parent.mkdir(parents=True, exist_ok=True)
        a.markdown.parent.mkdir(parents=True, exist_ok=True)
        a.json.write_text(j, encoding="utf-8")
        a.markdown.write_text(m, encoding="utf-8")
        print(f"Generated {len(data['events'])} events")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())

# Dacia MY26 Current Cennik — Six-Family Source-to-Master Reconciliation

Report ID: dacia_my26_current_cennik_page_evidence_reconciliation
Generated: 2026-12-27T17:50:28.954229+00:00
Analysed commit: 91959a9a547c5d8f2ed90247042bd0035d38e7f1
Status: needs_review
Scope: Six-family current MY26 Polish cennik source-to-master evidence reconciliation; read-only, with retained analyses reused after fingerprint validation.
- **Status:** pass
- **Generated:** 2026-12-27T17:50:28.954229+00:00
- **Main snapshot:** 91959a9a547c5d8f2ed90247042bd0035d38e7f1
- **Prior analysis run:** 51999034361
- **Validated fingerprinted paths:** 122

## Current cennik page coverage

| Family | Source code | Physical pages | Dispositioned pages | Status |
|---|---|---:|---:|---|
| Sandero / Sandero Stepway | src_pl_sandero_stepway_price_my26_20261102 | 9 | 9 | unknown |
| Duster | src_pl_duster_price_my26_20261102 | 10 | 10 | unknown |
| Jogger | src_pl_jogger_price_my26_20261208 | 9 | 9 | unknown |
| Bigster | src_pl_bigster_price_my26_20261102 | 8 | 8 | unknown |
| Spring | src_pl_spring_price_my26_20260206 | 7 | 7 | unknown |
| Striker | src_pl_striker_price_my26_20261102 | 8 | 8 | unknown |

## Reused exact-fact and price results

- Exact-fact ledger: **2278** facts; dispositions {"already_correct": 2278}.
- Catalogue prices: **75** facts; dispositions {"already_correct": 75}.
- Both analyses are reused from the immutable artifact after archive and live-input fingerprint validation; neither is recomputed.

## Semantic deferrals

- **Bigster — paired 4x2/4x4 dimensions** (page 7): The diagram does not establish a safe exact pairing for all paired values; do not infer drivetrain mapping.
- **Sandero / Sandero Stepway — Eco-G 120 injection and LPG-capacity semantics**: The source wording does not establish fuel-specific injection or total-versus-fillable capacity semantics.
- **Jogger — historical October special-paint text-layer delta** (page 3): The November source and current master are retained; historical extracted-text discrepancy remains separate and non-blocking.
- **Jogger — Eco-G 120 automatic 80–120 km/h elasticity for LPG and petrol** (page 9): The 2026-12-08 cennik does not state these four fuel/configuration slots; earlier Eco-G 100/manual brochure values are not transferable across powertrain/transmission variants.
- **Spring — P marker applicability** (page 4): P is not interpreted as optional, standard, unavailable or package-included without an authoritative legend.
- **Striker — Hybrid 155 CO2 95/96** (page 6): The printed pair has no exact grade/wheel applicability crosswalk.

## Scope and safeguards

- Read-only: no master-data writes, import/apply operations, package activation, PDF extraction or rendering.
- Reuses the immutable prior exact-fact ledger and catalogue-price comparison only after archive SHA-256 and every retained live-input fingerprint match.
- A fingerprint mismatch blocks reuse and lists every differing input; the ledger and price comparison are never recomputed automatically.
- Uses retained source-specific page reviews and existing import specifications; it does not re-extract or independently OCR/parse printed cells.
- The importer audit checks existing model master/import contracts. The row-level price comparison consumes retained exact price facts for all six families; it remains a price-only check, not a full equipment/technical cell audit.
- A PASS means archive identity, all retained input fingerprints, page coverage, retained evidence references and all six importer contracts are valid; semantic deferrals remain explicit.


## Deferred fingerprint refresh — 2026-12-28

This six-family read-only reconciliation is marked `needs_review` because the active Jogger Expression Eco-G 120 automatic package changed `data/master/configuration_attribute_values.csv` after this report's input fingerprints were generated. Existing archived-source and page-evidence reviews are retained; no PDF pages need to be re-extracted. Re-run the fingerprint reconciliation after PR #1327 closes. This deferral does not invalidate the scoped Jogger brochure observations or authorize unrelated imports.

# Dacia MY26 Current Cennik — Live Master Inventory and Residual Dispositions

Report ID: dacia_my26_current_cennik_live_master_inventory_20261226_001
Generated: 2026-12-29T18:54:09.308422+00:00
Analysed commit: 56c5583ddf2948c2531dfd24c723f6ea38792349
Status: needs_review
Scope: Live inventory of source-linked master rows for the six manifest-selected Polish MY26 cennik families. Carries forward completed ledger and price receipts without rebuilding them; named residuals remain explicit.

## Current-source master inventory

| Model | Date | Links | Price rows | Commercial mappings | Scalars | Availability | Ranges |
|---|---:|---:|---:|---:|---:|---:|---:|
| Sandero / Sandero Stepway | 2026-11-02 | 19 | 15 | 209 | 111 | 27 | 0 |
| Duster | 2026-11-02 | 16 | 0 | 64 | 18 | 0 | 0 |
| Jogger | 2026-12-08 | 13 | 2 | 16 | 2 | 151 | 0 |
| Bigster | 2026-11-02 | 3 | 13 | 86 | 3 | 0 | 0 |
| Spring | 2026-02-06 | 3 | 3 | 10 | 2 | 0 | 0 |
| Striker | 2026-11-02 | 11 | 11 | 121 | 480 | 682 | 21 |

**Totals:** 65 links; 44 directly source-linked price rows; 506 commercial mappings; 616 scalar observations; 860 availability observations; 21 ranges.

## Reused completed results

- Exact-fact ledger: 2,278/2,278 already correct (run 51999034361); not rebuilt.
- Catalogue-price comparison: 75/75 matched; not rerun.
- Bigster Hybrid 155 dimensions: 18 selected slots already present.
- Striker page 7 dimensions: 121 observations already present.

## Residual dispositions

- **semantic_deferral — bigster-paired-dimensions:** Bigster — page 7: Paired 4x2/4x4 dimensions lack exact drivetrain pairing.
- **semantic_deferral — sandero-ecog120-capacity:** Sandero / Sandero Stepway — technical table: Injection and LPG-capacity semantics remain ambiguous.
- **semantic_deferral — jogger-ecog120-elasticity:** Jogger — page 9: Four Eco-G 120 automatic elasticity slots are not stated in the current cennik.
- **semantic_deferral — spring-p-marker:** Spring — page 4: P marker applicability has no authoritative legend.
- **semantic_deferral — striker-hybrid155-co2:** Striker — page 6: Hybrid 155 CO2 pair lacks exact grade/wheel applicability.
- **conflict — duster-voltage:** Duster — technical table: 230/260 V conflict remains unresolved.
- **needs_review — jogger-metallic-paint:** Jogger — commercial matrix: Metallic-paint applicability remains unresolved.
- **needs_review — bigster-hdc:** Bigster — equipment matrix: Hill-descent-control grade/drivetrain applicability remains unresolved.
- **conflict — spring-power-battery:** Spring — technical table: Power/battery source conflict remains unresolved.
- **needs_review — striker-tyre-interior:** Striker — technical table: Tyre fitment and interior-dimension applicability remain unresolved.
- **needs_review — sandero-interior-trim:** Sandero / Sandero Stepway — technical/equipment pages: Interior dimensions and trim semantics remain unresolved.

## Scope limits

- Read-only inventory of existing master rows by the six current source codes; no master writes or import operations.
- Does not rerun the 2,278-fact ledger or the 75/75 catalogue-price comparison.
- Does not extract, render, OCR or recount PDFs and does not claim complete printed-cell reconciliation.
- Source-linked counts are inventory totals, not proof that every printed source cell has a correct natural-key mapping.
- Named conflicts and semantic deferrals remain open for exact evidence or approved attribute contracts.

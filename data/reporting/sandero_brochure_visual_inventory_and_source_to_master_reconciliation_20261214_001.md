# Sandero hatchback brochure — full visual inventory and source-to-master closeout

- Report ID: sandero_brochure_visual_inventory_and_source_to_master_reconciliation_20261214_001
- Package ID: sandero_brochure_visual_inventory_and_source_to_master_reconciliation_20261214_001
- Source: `src_pl_sandero_brochure_20260202`
- Source SHA-256: `adee5017a405a22dffaca0555b47b84b718f2166534652c9863ba2f97f325f97`
- Pages: 21
- Coverage: **fully_assimilated_with_deferrals**
- Master data changed: no

## Provenance

- Report ID: sandero_brochure_visual_inventory_and_source_to_master_reconciliation_20261214_001
- Generated: 2026-12-15T15:20:00+01:00
- Analysed commit: fdb47654ffc62596a4a796058f050389f9b5742c
- Status: needs_review
- Review note: Upstream source registry notes changed in PR #1104. Vehicle facts, source identity and page evidence are unchanged; provenance remains deferred until the dependent report is regenerated or revalidated against the updated source registry.
- Scope: Complete 21-page Polish Sandero hatchback brochure visual inventory and source-to-master reconciliation, reusing historical page reviews and verified render receipts; no new master-data mutation.

## Page coverage

| Physical PDF pages | Evidence | Treatment |
|---|---|---|
| 1–7 | Verified initial render receipt | Reused retained page hashes; no rerender |
| 8–10 | Verified residual render receipt and source-to-master reconciliation | Reused exact visual and semantic dispositions |
| 11–15 | Verified initial render receipt | Reused retained page hashes; no rerender |
| 16–19 | Historical visual review recorded by PR #752 and source audit | Reused; no rerender |
| 20–21 | Verified initial render receipt | Reused retained page hashes; no rerender |

## Reconciliation result

- New observations: 0
- New availability records: 0
- New source links: 0
- New attributes: 0
- New import specifications: 0
- Duplicate imports: 0
- Master-data mutation: none

Pages 8–10 were reconciled against accepted observations 9054–9065 and stronger dated official MY26 equipment evidence. No additional import was justified.

## Explicit deferrals

- **78 l under-floor compartment:** no dedicated canonical attribute or configuration-specific applicability boundary.
- **Gear-specific elasticity:** retained as documentary evidence pending a matching canonical attribute/context.
- **Accessories:** excluded from factory-configuration equipment relations.
- **Media Nav Live six-speaker option:** not treated as standard Media Display equipment.
- **Technical semantics:** TCe 100 power, Eco-G 120 gearbox wording, width semantics and country-dependent WLTP placeholders retain their source-aware qualification/conflict boundaries.

## Evidence paths

- `project/source-audit/sandero-brochure-20260202-audit.md`
- `data/reporting/sandero_brochure_gap_closure_20261212_001.json`
- `data/reporting/sandero_brochure_pages_8_10_source_to_master_reconciliation_20261214_001.json`
- `data/reporting/sandero_render_artifact_verification_receipt_20261214_001.json`
- `data/reporting/sandero_residual_pages_8_10_verification_receipt_20261214_001.json`

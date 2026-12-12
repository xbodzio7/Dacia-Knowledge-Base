# Portfolio Missing-Data Backlog Refresh After Duster Mini Import

- Report ID: `dacia_portfolio_missing_data_backlog_refresh_20261211_001`
- Status: complete
- Generated: 2026-12-12
- Provenance generated at: `2026-12-12T12:51:05+00:00`
- Report freshness status: `needs_review` (dated diagnostic; not a live post-import completeness result)
- Analysed main commit: `155753ce02f4e0fd9ed411cadb97b22a03b4eeb2`
- Fingerprinted direct inputs: 44 (see the registered metadata sidecar)
- Workflow run: [#48975876954](https://github.com/xbodzio7/Dacia-Knowledge-Base/actions/runs/48975876954)
- Diagnostic artifact: `dkb-source-gap-diagnostics` (#16617601075)
- Build artifact: `dacia-knowledge-base-build` (#16618070436)

## Portfolio reconciliation

| Metric | Result |
|---|---:|
| Active portfolio configurations | 105 |
| Scoped configurations | 95 unique / 102 scope assignments |
| Completeness scopes | 25 |
| Missing technical slots | 27 occurrences / 25 unique |
| Missing equipment slots | 12 occurrences / 10 unique |
| Classified not applicable | 0 |
| Candidate source groups | 7 |
| Exhausted source groups | 7 |
| Eligible candidates | **0** |

The six Bigster automatic configurations remain in their separate review-only assessment. The four Sandero Hybrid 155 configurations remain unscoped because their scope files have no expected-slot definitions; their existing observations are retained without inventing a denominator.

## Exhausted source groups

All seven ranked Sandero cennik/configurator groups have completed source-gap reviews and are marked `source_exhausted_not_stated`. No new imports are authorized from those groups, and the previous searches are not repeated.

| Source | Configurations | Technical gaps | Equipment gaps | Status |
|---|---:|---:|---:|---|
| `src_pl_sandero_official_web_configurations_20260723` | 2 | 6 | 8 | exhausted |
| `src_pl_sandero_journey_ecog120_mt_20260626` | 2 | 8 | 0 | exhausted |
| `src_pl_sandero_expression_ecog120_mt_20260626` | 2 | 7 | 0 | exhausted |
| `src_pl_sandero_stepway_extreme_ecog120_at_20260626` | 2 | 2 | 2 | exhausted |
| `src_pl_sandero_stepway_extreme_ecog120_mt_20260626` | 2 | 2 | 0 | exhausted |
| `src_pl_sandero_stepway_expression_ecog120_at_20260626` | 2 | 1 | 2 | exhausted |
| `src_pl_sandero_stepway_expression_ecog120_mt_20260626` | 2 | 1 | 0 | exhausted |

## Next package selected

`sandero_brochure_gap_closure_20261212_001` — use the existing, hash-verified Sandero brochure source `src_pl_sandero_brochure_20260202`. Review only the relevant brochure evidence on pages 7, 13, 14 and 18 and import exact missing values for source-linked Eco-G 120 Expression/Journey configurations. Keep optional Media Nav and accessory-only YouClip points separate. Do not reopen exhausted cennik/configurator searches or repeat prior PDF extraction.

## Provenance

The diagnostic JSON, Markdown and metadata were produced by the workflow above. Their SHA-256 fingerprints are recorded in the companion JSON report. The metadata pins the input files to main commit `155753ce02f4e0fd9ed411cadb97b22a03b4eeb2`; the complete diagnostic bundle remains available in the linked Actions artifact.

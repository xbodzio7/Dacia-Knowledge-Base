# Change-impact matrix — Striker source-scoped semantic label aliases

## Package identity

- Package: `striker_source_label_aliases_20261223`
- PR: #1231
- Base SHA: `a5e5d1715e3344fb12053a7fb581f56e5726329a`
- Candidate head SHA: pending exact-head rerun after matrix addition
- Change owner: DKB autonomous maintainer
- Source/evidence IDs: `src_pl_striker_price_my26_20261102`; existing owner-provided triage reports for pages 1, 2, 3, 4, 5, 6 and 8; existing canonical master snapshot.

## Change inventory

| Entity type | Exact IDs | Added | Changed | Removed | Evidence / reason |
|---|---|---:|---:|---:|---|
| Source-scoped attribute label aliases | 45 exact Polish field labels mapped to active canonical attribute codes for `src_pl_striker_price_my26_20261102` | 45 | 0 | 0 | Review-only alias metadata in `data/source_intake/attribute_label_aliases.csv`; no master observations added. |
| Models | No model identity changes | 0 | 0 | 0 | Existing Striker identity preserved. |
| Versions | No version identity changes | 0 | 0 | 0 | Existing MY26 source/version scope preserved. |
| Configurations | No configuration identity or status changes | 0 | 0 | 0 | Eleven existing source-linked configurations remain unchanged. |
| Sources | No source registry records changed | 0 | 0 | 0 | Existing source code, path, date and SHA remain unchanged. |
| Source mappings | No source/configuration links changed | 0 | 0 | 0 | Candidate-to-configuration assignment remains review-only and is never inferred. |
| Reporting scopes | No completeness/comparison scope changes | 0 | 0 | 0 | No persisted report specification or portfolio scope changed. |

## Change-impact matrix

| Area | Required evidence | Result (PASS / FAIL / N/A) | Evidence (command: ... / artifact: ...) | Notes / unresolved items |
|---|---|---|---|---|
| Canonical registries | Exact IDs and referential integrity | PASS | artifact: data/source_intake/attribute_label_aliases.csv | Observed: 45 source-scoped labels are recorded; all 45 target codes exist as active canonical attributes in the package attribute registry; no master observation rows are added or changed. |
| Configuration inventory | Active/inactive classification and source-backed applicability | N/A | artifact: data/master/source_configurations.csv | N/A: no source/configuration links or configuration statuses changed; unresolved multi-configuration candidate assignments remain review-only. |
| Portfolio summaries | Derived counts reconcile with emitted records | N/A | artifact: project/state.json | N/A: no configuration, price, attribute-observation or master-row totals changed; the alias file is source-intake review metadata, not master data. |
| Comparison scopes | Supported inclusion and reconciled pair/scope totals | N/A | artifact: data/reporting/configuration_completeness.json | N/A: no comparison or completeness specification changed. |
| Reports | Direct/transitive consumers reviewed; findings re-evaluated | N/A | artifact: tools/dkb_ollama_candidate_batch_triage.py | N/A: no persisted reporting artifact or report registry changed; candidate-domain counts are emitted only by the review-only triage report. |
| Exports and release assets | Model/version/configuration coverage and deterministic outputs | PASS | artifact: .github/workflows/build-striker-ollama-package.yml | Observed: the Striker package workflow copies the source-scoped alias registry into package data/source_intake alongside the read-only master snapshot; no customer-facing export schema changed. |
| Historical tests | Package-owned fixtures unchanged and passing | N/A | artifact: tests/test_dkb_ollama_candidate_canonical_triage.py | N/A: no historical vehicle/source fixture is edited; the existing triage test methods are extended with source-label, domain, scalar-normalization and multi-configuration regression assertions; exact-head CI remains the test result authority. |
| Tooling | Isolated package/release tests; no real remote access | PASS | artifact: tools/dkb_ollama_candidate_canonical_triage.py | Observed: source-label aliases are exact and source-scoped, inactive/unknown targets fail closed, numeric comparison accepts only one scalar, and no fuzzy matcher, import-spec writer or master-data write path is introduced. |
| Generated documentation | Canonical generators and baseline checks pass | N/A | artifact: project/DKB_AUTONOMOUS_ENGINE_PHASE_3.md | N/A: only maintained narrative documentation is extended; canonical state counters and generated summary blocks are unchanged and are checked by the required documentation-baseline gate. |
| CI | Required checks pass on exact final head SHA | N/A | artifact: project/packages/CHANGE_IMPACT_MATRIX_striker_source_label_aliases_20261223.md | N/A: GitHub Actions evaluates the final exact head; this matrix does not pre-certify its own commit. All six required checks remain mandatory before auto-merge can complete. |

## Test-contract review

- [x] Mutable portfolio-wide counts are derived from canonical registries, not copied into tests as unexplained literals.
- [x] Exact counts are limited to immutable fixtures or explicitly frozen, versioned contracts.
- [x] Existing package tests remain bounded to their own manifests and source/configuration scopes.
- [x] New package records are asserted exactly once, with explicit negative checks for duplicates/out-of-scope records.
- [x] Aggregate counts are reconciled independently against emitted records.
- [x] Historical snapshots and release baselines were not regenerated from current live data.
- [x] Changed report dependencies are reviewed; stale reports remain needs_review until re-evaluated.
- [x] Package lifecycle tests use fresh temporary repositories/staging areas and a local bare remote if push behavior is tested.
- [x] Negative-path fixtures cannot contaminate success-path tests.
- [x] The final diff was reviewed against the exact base SHA.

## Failure classification

| Failure | Category (product / stale report / brittle test / fixture leak / environment / external service) | Evidence inspected | Corrective action | Re-run result |
|---|---|---|---|---|
| Initial Quality head failed because a source-intake path changed without the required package change-impact matrix | environment | artifact: tools/change_impact_matrix.py | Add this complete matrix in the same PR; do not weaken the gate or modify source/master data to avoid it. | Matrix gate passed on the next head. |
| Candidate-domain regression test did not recognize the Polish inflected form “Najmie” beside a generic price value | brittle test | artifact: tests/test_dkb_ollama_candidate_canonical_triage.py | Match the shared Polish stem “najm” only in the short quote window around the candidate value; keep the catalogue-price context test and rerun full suite. | Pending exact-head Quality rerun after the inflection fix. |

Do not mass-update expected counts or refresh report fingerprints until the changed records and their ownership have been inspected.

## Closure

- Final tested head SHA: pending exact-head CI after this matrix commit; record the final SHA in the PR review/description.
- Required checks: all six required checks must pass on one exact final head SHA.
- Unresolved findings: compound values, ranges, OCR-corrupted values, ambiguous labels and per-trim configuration assignment remain review-only; no fact is inferred or imported.
- Merge decision: keep PR open until the exact-head required checks pass; auto-merge remains gated by repository protection.

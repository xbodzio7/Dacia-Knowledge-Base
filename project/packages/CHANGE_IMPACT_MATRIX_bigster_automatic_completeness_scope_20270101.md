# Change-impact matrix — Bigster automatic technical completeness scope

## Package identity

- Package: Bigster automatic technical completeness scope
- PR: #1360
- Base SHA: 7ceea4185f18ae85b9bfc120cce4a6ee42b6f0a4
- Candidate head SHA: 0125988e962bf2c0458aeb3a7a5dbbf412f53329 (before adding this required matrix; final head will be revalidated)
- Source/evidence IDs: existing source `src_pl_bigster_price_my26_20261001`; six exact active Bigster MY26 automatic configurations; no new source registration or observation
- Scope: declare the existing 37 exact technical slots (34 distinct attributes) and reconcile the existing 94-item equipment scope for six configurations. No master-data observations, configuration, attribute, source, mapping or publication changes.

## Change inventory

| Entity type | Exact IDs / paths | Added | Changed | Removed | Evidence / reason |
|---|---|---:|---:|---:|---|
| Configuration values | Existing 37 source-linked rows per each of six Bigster automatic configurations | 0 | 0 | 0 | Existing 2026-10-01 Polish cennik observations; scope declaration only |
| Availability records | Existing 94 equipment attributes per each of six configurations | 0 | 0 | 0 | Existing exact-source availability records; no status changes |
| Sources / source mappings | none | 0 | 0 | 0 | Existing source registration and exact configuration mappings reused |
| Reporting scopes | two Bigster completeness JSON files | 0 | 2 | 0 | Declare the same 37 technical slots for the six exact configurations |
| Analysis / report output | existing missing-data analysis JSON and Markdown | 0 | 2 | 0 | Add exact technical denominator and source-match counts to the existing report |
| Analysis tooling / tests | existing portfolio audit tool and focused test | 0 | 2 | 0 | Calculate exact technical-slot matches and assert the six exact scopes |

## Change-impact matrix

| Area | Required evidence | Result (PASS / FAIL / N/A) | Evidence (command: ... / artifact: ...) | Notes / unresolved items |
|---|---|---|---|---|
| Canonical registries | Exact IDs and referential integrity | N/A | artifact: data/master/sources.csv | No canonical registry, source, mapping, master value or availability record is added or changed. |
| Configuration inventory | Active/inactive classification and source-backed applicability | PASS | artifact: data/reporting/bigster_mildhybridg140_4x2_automatic_completeness.json | Observed: the two existing scope files identify the six exact active configurations; no configuration lifecycle or applicability record is changed. |
| Portfolio summaries | Derived counts reconcile with emitted records | PASS | artifact: data/reporting/existing_configuration_missing_data_analysis.json | Observed: each of the six configurations has 37/37 exact-source technical slots (34 distinct attributes) and 94/94 exact-source equipment attributes; HDC remains a separate unresolved boundary. |
| Comparison scopes | Supported inclusion and reconciled pair/scope totals | PASS | artifact: data/reporting/bigster_tribrid150_4x4_automatic_completeness.json | Observed: both powertrain scope files declare the same 37 exact attribute/fuel slots; separate petrol/LPG slots are retained for CO2, combined consumption and tank capacity. No values are transferred between configurations. |
| Reports | Direct/transitive consumers reviewed; findings re-evaluated | PASS | artifact: data/reporting/existing_configuration_missing_data_analysis.md | Observed: the existing report now exposes expected, matched and missing technical slots alongside the 94-item equipment assessment; all six technical missing lists are empty. HDC applicability remains explicitly unresolved. |
| Exports and release assets | Model/version/configuration coverage and deterministic outputs | N/A | artifact: .github/workflows/data-product-release.yml | No export definition, release asset, tag or publication is changed; version 1.22.0 remains unpublished. |
| Historical tests | Package-owned fixtures unchanged and passing | N/A | artifact: tests/test_existing_configuration_missing_data_analysis.py | No historical fixture or release baseline is regenerated. New assertions are scoped to the six current Bigster completeness assessments; the first Quality run stopped before executing the test suite. |
| Tooling | Isolated package/release tests; no real remote access | PASS | artifact: tools/existing_configuration_missing_data_analysis.py | Observed: the analysis derives expected technical slot keys from each declared scope and intersects them with exact configuration/attribute/fuel observations; no network, importer or remote mutation is introduced. |
| Generated documentation | Canonical generators and baseline checks pass | N/A | artifact: project/STATE_SUMMARY.md | No project-state or managed documentation file is changed by this PR. Repository baseline checks are evaluated independently. |
| CI | Required checks pass on exact final head SHA | N/A | artifact: .github/workflows/quality.yml | No workflow or protection setting is changed. The first exact-head Quality run failed only in the Python 3.14 change-impact-matrix step because this matrix was absent; all other observed check runs completed successfully. Re-run all required checks on the final head before merge. |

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
| Python 3.14 Quality gate stopped at the change-impact-matrix contract because this PR had no matrix file | brittle test / missing required review artifact | artifact: tools/change_impact_matrix.py | Add this PR-scoped matrix using the exact required sections, checklist and evidence syntax | Pending exact-final-head Quality rerun |

## Closure

- Final tested head SHA: pending after matrix addition and exact-head validation
- Required checks: pending rerun; do not merge until every required check succeeds on the same final head SHA
- Unresolved findings: HDC applicability remains Do sprawdzenia; no HDC value or powertrain applicability is inferred
- Merge decision: merge only after all six required checks pass on the same final head SHA; no 1.22.0 publication

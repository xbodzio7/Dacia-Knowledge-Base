# Change-impact matrix — Sandero Hybrid 155 source-scoped completeness

## Package identity

- Package: `sandero_hybrid155_source_scoped_completeness_20270101`
- PR: #1362 — https://github.com/xbodzio7/Dacia-Knowledge-Base/pull/1362
- Base SHA: `f01a5506ebdd751eec604b67891c0ffb29263e0b`
- Candidate head SHA: pending exact-head validation
- Change owner: project owner-authorized full portfolio missing-value audit
- Source/evidence IDs: `src_pl_sandero_stepway_price_my26_20260811` (source registry ID 109); `src_pl_sandero_stepway_price_my26_20261102` (source registry ID 127); retained full extract and existing November import specification
- Scope: define per-configuration, per-source/date expected technical and equipment slots for the four active Sandero Hybrid 155 configurations; assess exact-source matches; preserve a separate deferred boundary for the retained August 2026 page-6 dimension diagrams. No master-data observations or source mappings are changed.

## Change inventory

| Entity type | Exact IDs / paths | Added | Changed | Removed | Evidence / reason |
|---|---|---:|---:|---:|---|
| Models / versions / configurations | none | 0 | 0 | 0 | Existing four active Hybrid 155 configurations only |
| Sources / source mappings | source IDs 109 and 127 | 0 | 0 | 0 | Existing source registry entries and exact configuration mappings reused |
| Reporting scope | `data/reporting/sandero_hybrid155_automatic_completeness.json` | 0 | 1 | 0 | Replace empty placeholder with exact configuration/source/date scopes |
| Analysis / report output | existing missing-data JSON, Markdown and metadata sidecar | 0 | 3 | 0 | Refresh the existing report in place; keep `needs_review` and existing portfolio totals |
| Analysis tooling / tests | `tools/existing_configuration_missing_data_analysis.py`; `tests/test_existing_configuration_missing_data_analysis.py` | 0 | 2 | 0 | Evaluate source-specific technical/equipment slots and assert exact reconciliation |
| Project state / continuity | `project/state.json`; `project/SESSION_CONTINUITY.md` | 0 | 2 | 0 | Record completed scope definition and deferred dimension boundary |
| Master data | configurations, values, availability, sources, source mappings, attributes | 0 | 0 | 0 | No master-data writes or new provenance records |

## Change-impact matrix

| Area | Required evidence | Result (PASS / FAIL / N/A) | Evidence (command: ... / artifact: ...) | Notes / unresolved items |
|---|---|---|---|---|
| Canonical registries | Exact IDs and referential integrity | N/A | artifact: data/master/sources.csv | No canonical registry, source, mapping, attribute, configuration, scalar observation or availability row is added or changed. |
| Configuration inventory | Active/inactive classification and source-backed applicability | PASS | artifact: data/reporting/sandero_hybrid155_automatic_completeness.json | Observed: the four exact active Hybrid 155 configuration codes each retain their existing source mappings to both dated cennik sources; no configuration applicability is inferred across grades or models. |
| Portfolio summaries | Derived counts reconcile with emitted records | PASS | artifact: data/reporting/existing_configuration_missing_data_analysis.json | Observed: all four configurations reconcile 100/100 mapped technical slots and 285/285 source-specific equipment observations in aggregate; the 86 source-scoped portfolio still has 27 technical and 10 unique equipment gaps. |
| Comparison scopes | Supported inclusion and reconciled pair/scope totals | PASS | artifact: data/reporting/sandero_hybrid155_automatic_completeness.json | Observed: Sandero Expression 30/30 technical and 72/72 equipment; Sandero Journey 30/30 and 70/70; Stepway Expression 20/20 and 73/73; Stepway Extreme 20/20 and 70/70. Each dated source is checked independently. |
| Reports | Direct/transitive consumers reviewed; findings re-evaluated | PASS | artifact: data/reporting/existing_configuration_missing_data_analysis.md | Observed: the existing portfolio report now includes a separate source-scoped Sandero assessment. The retained August page-6 dimension diagrams remain explicitly deferred; no claim is made that their values have been imported or validated for these configurations. Report metadata remains `needs_review`. |
| Exports and release assets | Model/version/configuration coverage and deterministic outputs | N/A | artifact: .github/workflows/publish-approved-data-product.yml | No export, release asset, tag, publication or comparator version is changed; 1.22.0 remains paused. |
| Historical tests | Package-owned fixtures unchanged and passing | N/A | artifact: tests/test_existing_configuration_missing_data_analysis.py | The focused assertions cover all four exact configurations, both dated source scopes, 100/100 technical matches, 285/285 equipment matches and the deferred dimension review status; execution is pending on the final PR head. |
| Tooling | Isolated package/release tests; no real remote access | PASS | artifact: tools/existing_configuration_missing_data_analysis.py | Observed: the portfolio audit intersects each expected technical slot and equipment attribute with rows for the same configuration and exact source/date; no network, importer or remote mutation is introduced. |
| Generated documentation | Canonical generators and baseline checks pass | N/A | artifact: project/STATE_SUMMARY.md | No field rendered in the generated state summary changes; canonical project state and session continuity carry the progress detail. The baseline check will still run on the PR head. |
| CI | Required checks pass on exact final head SHA | N/A | artifact: .github/workflows/quality.yml | No workflow or protection setting is changed. All six required checks must pass on the same final head SHA before merge. |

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
| Initial comparison-bundle/release regression runs exposed two legacy scope-contract requirements: non-empty top-level/per-configuration `source_code` and schema `version: 1` | brittle test / compatibility contract | artifact: data/reporting/sandero_hybrid155_automatic_completeness.json | Preserve the legacy `version: 1`, root/per-configuration August `source_code` fields, and the new independent dated `source_scopes` used only by the full-portfolio assessment | Compatibility fixes committed; exact-head reruns pending |
| Initial change-impact validation treated Markdown code ticks as part of the evidence path, so every referenced artifact appeared missing | brittle test / matrix contract | artifact: project/packages/CHANGE_IMPACT_MATRIX_sandero_hybrid155_source_scoped_completeness_20270101.md | Remove code ticks from all machine-checked `artifact:` evidence paths while retaining inline code formatting in descriptive prose | Plain repository-relative paths committed; exact-head rerun pending |

## Closure

- Final tested head SHA: pending exact-head CI
- Required checks: Python 3.10, Python 3.13, Python 3.14, Package workflow / Windows, Generated documentation / documentation-baseline --check, Repository state / project-state --check
- Unresolved findings: August 2026 page-6 model-level dimensions remain a separate exact-applicability/temporal mapping review; HDC remains unresolved; 27 technical and 10 unique equipment gaps remain in the 86 source-scoped configurations.
- Merge decision: merge only after all six required checks pass on the same final head SHA; no 1.22.0 publication.

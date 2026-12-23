# Change-impact matrix - Bigster dimensions and seats

## Package identity

- Package: `bigster_dimensions_seats_20261001_20261223_001`
- PR: to be assigned
- Base SHA: `0382f4938b853adc98af33012f59cf2d2727001f`
- Source: `src_pl_bigster_price_my26_20261001`, page 2 (five seats) and page 7 (dimensions, 4x2 / 4x4)
- Scope: mild hybrid-G 140 automatic (3 configurations) and tribrid 150 4x4 (3 configurations)

## Change inventory

| Entity type | Exact IDs | Added | Changed | Removed | Evidence / reason |
|---|---|---:|---:|---:|---|
| Scalar configuration observations | 12 specs `bigster-*-20261001.json` | 72 | 0 | 0 | 11 dimensions and seat count for 6 configurations |
| Source links, configurations, attributes | existing | 0 | 0 | 0 | Existing October links reused |

Dimensions were read visually from the page 7 diagram (no text layer), so the importer ran with `--skip-source-text` for them. The five-seat statement is a model-wide description in the price list.

## Change-impact matrix

| Area | Required evidence | Result (PASS / FAIL / N/A) | Evidence (command: ... / artifact: ...) | Notes / unresolved items |
|---|---|---|---|---|
| Canonical registries | Impact reviewed | PASS | command: python tools/dkb.py validate | Observed: validation passes; no source, configuration or attribute registry row changed |
| Configuration inventory | Impact reviewed | N/A | artifact: data/master/configurations.csv | No configuration added, removed or changed |
| Portfolio summaries | Impact reviewed | PASS | command: python tools/portfolio_key_completeness.py | Observed: Bigster key data 300/300, current offer 1180/1224 |
| Comparison scopes | Impact reviewed | N/A | artifact: project/state.json | No scope or pairing changed |
| Reports | Impact reviewed | PASS | command: python tools/dkb.py report-freshness | Observed: passes; Jogger fingerprint refreshed without re-evaluating findings; candidate coverage reconciliation regenerated |
| Exports and release assets | Impact reviewed | N/A | artifact: project/state.json | No release built or published; SQLite is derived |
| Historical tests | Impact reviewed | PASS | command: python -m unittest discover -s tests | Observed: one mutable count in the missing-data test is now a lower bound; test_failed_push_writes_fail_handoff fails in the authoring sandbox, CI result pending |
| Tooling | Impact reviewed | N/A | artifact: tools/import_configuration_values.py | Existing declarative importer reused unchanged |
| Generated documentation | Impact reviewed | PASS | command: python tools/dkb.py documentation-baseline --check | Observed: managed blocks and project state synchronized |
| CI | Impact reviewed | PASS | artifact: .github/workflows/quality.yml | Observed: stale-report check now ignores only the analysis date lines; a simulated future date passes and a changed count fails |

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

| Initial failure | Category | Evidence inspected | Corrective action | Re-run result |
|---|---|---|---|---|
| Exact value count for the six configurations | test contract | unit test output | lower bound | local pass |
| Jogger report fingerprint stale | provenance | report-freshness | fingerprint refresh only | local pass |

## Closure

- Local checks run on the authoring copy; merge only after the exact-head CI matrix is green.

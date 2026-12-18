# Change-impact matrix — canonical attribute alias write protection

## Package identity

- Package: `attribute_alias_write_protection_20261218`
- PR: #1144
- Base SHA: `07f88c59afd725d98108bddd373b541623dfd405`
- Candidate head SHA: pending final exact-head validation
- Change owner: DKB autonomous maintainer
- Source/evidence IDs: canonical registry `data/master/attributes.csv`; controlled domain `data/master/enums/drive_types.csv`; no new external source records.

## Change inventory

| Entity type | Exact IDs | Added | Changed | Removed | Evidence / reason |
|---|---|---:|---:|---:|---|
| Attribute alias registry | Five alias codes: drive_layout, vehicle_length, vehicle_height, number_of_cylinders, number_of_gears | 5 | 0 | 0 | New read-legacy-only mappings to active canonical attributes |
| Controlled enum values | `drive_type=4x2` | 1 | 0 | 0 | Neutral source-faithful two-wheel-drive value; does not infer axle |
| Reporting scope | `configuration_completeness.json` | 0 | 1 | 0 | Removes duplicate legacy drive_layout slot; retains existing undated drive_type scope |
| Scalar observations | No rows | 0 | 0 | 0 | Historical observations preserved; no master value migration |
| Configurations / sources / source links | No identity changes | 0 | 0 | 0 | Existing identities and provenance retained |
| Importers / validators / tests | Alias validator, scalar and range import guards, configurator import path and modal reconciliation | 1 package | 5+ | 0 | Prevent future duplicate writes and retain exact drive semantics |

## Change-impact matrix

| Area | Required evidence | Result (PASS / FAIL / N/A) | Evidence (command: ... / artifact: ...) | Notes / unresolved items |
|---|---|---|---|---|
| Canonical registries | Exact IDs and referential integrity | PASS | artifact: data/master/attribute_aliases.csv | Observed: five aliases point directly to active canonical attributes; the registry validator rejects duplicate, self-referential and chained aliases. |
| Configuration inventory | Active/inactive classification and source-backed applicability | N/A | artifact: data/master/source_configurations.csv | No configuration, source or source/configuration relationship was added, removed or reclassified. |
| Portfolio summaries | Derived counts reconcile with emitted records | N/A | artifact: project/state.json | No portfolio configuration or observation totals changed; only one controlled enum value and five alias definitions were added. |
| Comparison scopes | Supported inclusion and reconciled pair/scope totals | PASS | artifact: data/reporting/configuration_completeness.json | Observed: the active completeness specification contains one canonical drive_type slot and no duplicate drive_layout slot; the pre-existing undated drive_type slot remains available to historical source rows. |
| Reports | Direct/transitive consumers reviewed; findings re-evaluated | PASS | artifact: project/ATTRIBUTE_CANONICALIZATION_AUDIT.md | Observed: the audit records five read-legacy-only aliases, the unresolved historical drive_layout migration boundary and the no-inference rule for 4x2. |
| Exports and release assets | Model/version/configuration coverage and deterministic outputs | N/A | artifact: tools/build_sqlite.py | No release schema or product asset was changed; the existing SQLite builder discovers master CSV tables dynamically. |
| Historical tests | Package-owned fixtures unchanged and passing | PASS | artifact: tests/test_attribute_enum_domains.py | Observed: regression coverage asserts all five alias mappings, read-only rejection and continued acceptance of canonical drive_type. |
| Tooling | Isolated package/release tests; no real remote access | PASS | artifact: tools/validators/attribute_aliases.py | Observed: scalar and range importers reject registered alias codes before building import rows; configurator drive literals map only through the controlled enum. |
| Generated documentation | Canonical generators and baseline checks pass | PASS | artifact: project/state.json | Observed: state baseline is synchronized to 2,115 tests, 49 master CSV files and 24,290 master rows; generated summary and managed baseline blocks carry the same counters. |
| CI | Required checks pass on exact final head SHA | N/A | artifact: project/packages/CHANGE_IMPACT_MATRIX_attribute_alias_write_protection_20261218.md | Final exact-head CI status is recorded on PR #1144; this matrix intentionally does not self-reference a commit SHA that would change when the matrix is edited. |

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
| Quality change-impact gate required a package matrix for master/reporting-scope changes | tooling | Quality run #50263351267, Python 3.14 job | Added this package-specific matrix with all ten required areas | Pending final exact-head run |
| Historical completeness rejected seven existing Sandero drive_type observations because the slot was incorrectly dated | stale reporting scope | Quality run #50263351267, Python 3.14 job | Restored the existing drive_type slot to undated and removed it from the list of newly introduced 2026-08-09 slots | Pending final exact-head run |

## Closure

- Final tested head SHA: pending final CI run
- Required checks: all six required checks must pass on the exact final head
- Unresolved findings: historical drive_layout rows remain unchanged pending source-by-source migration; conflicting values must be deferred, not overwritten.
- Merge decision: do not merge until all six required checks pass.

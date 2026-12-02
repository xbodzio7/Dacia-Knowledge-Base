# Change-impact matrix — Stepway brochure page-19 historical availability

## Package identity

- Package: `sandero_stepway_brochure_page19_historical_availability_20261202_001`
- PR: #981
- Base SHA: `7d99eca79067527a51eba8292a53dfc316a401bf`
- Candidate head SHA: pending this matrix repair; all six required checks must pass on the resulting exact head
- Change owner: DKB maintainer
- Source/evidence IDs: `src_pl_sandero_stepway_brochure_20260202`; official PDF SHA-256 `800e6e6df78e55e9fd3ac270dd5df26447c82830c92ced112ee83c3b44595d48`; printed page 19

## Change inventory

| Entity type | Exact IDs | Added | Changed | Removed | Evidence / reason |
|---|---|---:|---:|---:|---|
| Models | `sandero_stepway_iii` | 0 | 0 | 0 | Existing model reused; no registry mutation |
| Versions | Essential, Expression, Extreme | 0 | 0 | 0 | Existing versions reused |
| Configurations | Five exact Eco-G 120 manual/automatic configurations | 0 | 0 | 0 | Exact source-configuration links reused |
| Sources | `src_pl_sandero_stepway_brochure_20260202` | 0 | 0 | 0 | Existing archived source and SHA-256 reused |
| Source mappings | Five existing source/configuration relationships | 0 | 0 | 0 | No source mapping mutation |
| Availability master observations | 15 proposed historical rows | 0 | 0 | 0 | Declarative specification only; not applied |
| Import specifications | `sandero_stepway_brochure_page19_historical_20260202.json` | 1 | 0 | 0 | Source-bounded proposal, application status prepared_not_applied |
| Tests | `test_sandero_stepway_brochure_page19_historical_availability_20261202.py` | 1 | 0 | 0 | Regression contract for source identity, scope, markers and duplicate prevention |

## Change-impact matrix

| Area | Required evidence | Result (PASS / FAIL / N/A) | Evidence (command: ... / artifact: ...) | Notes / unresolved items |
|---|---|---|---|---|
| Canonical registries | Exact IDs and referential integrity | PASS | artifact: data/master/source_configurations.csv | Observed: the source is linked to exactly five Eco-G 120 configurations; no model, version, configuration, source or source-mapping rows are changed |
| Configuration inventory | Active/inactive classification and source-backed applicability | PASS | artifact: data/imports/configuration_attribute_availability/sandero_stepway_brochure_page19_historical_20260202.json | Observed: the proposal contains exactly 15 dated availability records across three existing attributes and the five exact source-linked configurations; it is not represented as applied master data |
| Portfolio summaries | Derived counts reconcile with emitted records | N/A | artifact: project/state.json | No canonical portfolio entities or master observations are changed; no portfolio summary regeneration is in scope before application |
| Comparison scopes | Supported inclusion and reconciled pair/scope totals | N/A | artifact: project/state.json | No comparison-scope definitions or pair totals are changed because the proposal remains unapplied |
| Reports | Direct/transitive consumers reviewed; findings re-evaluated | N/A | artifact: project/SESSION_CONTINUITY.md | No generated or historical report is modified; page-19 source differences and explicit non-imports are documented, and report refresh is deferred until a supported import exists |
| Exports and release assets | Model/version/configuration coverage and deterministic outputs | N/A | artifact: project/state.json | No export schema, release asset, build or publication is changed by a prepared-only availability proposal |
| Historical tests | Package-owned fixtures unchanged and passing | PASS | artifact: tests/test_sandero_stepway_brochure_page19_historical_availability_20261202.py | Observed: the regression test asserts the exact source SHA/date, five-configuration scope, 15 unique natural keys, three marker maps, absence of duplicate master keys and prepared_not_applied status; Python 3.10 and 3.13 Quality jobs succeeded on the pre-repair head |
| Tooling | Isolated package/importer tests; no real remote access | N/A | artifact: data/imports/configuration_attribute_availability/sandero_stepway_brochure_page19_historical_20260202.json | The package does not implement or execute an importer; a dedicated source-hash-checked availability importer remains a separate required step before application |
| Generated documentation | Canonical generators and baseline checks pass | PASS | artifact: project/state.json | Observed: Repository Baselines run #46976371845 passed Repository state and Generated documentation checks on the pre-repair head; canonical state remains unchanged |
| CI | Required checks pass on exact final head SHA | N/A | command: python tools/change_impact_matrix.py --base-ref origin/main --head-ref HEAD | CI workflow definitions are unchanged in this PR; exact-head required checks remain a separate merge gate. At the inspected head Python 3.14 failed this matrix contract, so this N/A is not a CI acceptance or merge-readiness claim |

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

**Applicability note:** This PR adds a bounded declarative proposal and a read-only regression test only. It does not mutate master observations, portfolio summaries, comparison scopes, generated reports, exports, release assets, importer behavior or package lifecycle behavior. Checklist items concerning those unchanged surfaces are checked as scope/negative-boundary reviews, not as claims that those operations were executed.

## Failure classification

| Failure | Category (product / stale report / brittle test / fixture leak / environment / external service) | Evidence inspected | Corrective action | Re-run result |
|---|---|---|---|---|
| Initial PR head failed because the matrix filename did not follow the canonical uppercase package convention | CI contract | Quality run #46976249158, Python 3.14 log on the initial head | Rename the file to `CHANGE_IMPACT_MATRIX_sandero_stepway_brochure_page19_historical_availability_20261202_001.md` | Corrected filename is recognized on head `7eb550ae44662fb286ed54321486ab297bec7cc8` |
| Corrected PR head failed because the matrix omitted required sections, ten impact areas and the exact checked test-contract checklist | CI contract | Quality run #46976371837, Python 3.14 job #143805067096 | Complete this matrix against the repository template; retain the explicit unapplied-data and separate CI-gate boundaries | Pending exact-head Quality rerun |

Do not mass-update expected counts or refresh report fingerprints until the changed records and their ownership have been inspected.

## Closure

- Proposed observations: 10400–10414; no master rows added or changed.
- Reused: exact five source-configuration relationships and existing attributes/status vocabulary.
- Deferred: Media Nav Live internal contradiction; alternate centre-console representation; all later dated cennik observations remain separate.
- Final tested head SHA: pending matrix repair and exact-head CI.
- Required checks: Python 3.10, Python 3.13, Python 3.14, Package workflow / Windows, Repository state / project-state --check, Generated documentation / documentation-baseline --check.
- Unresolved findings: no supported availability importer is available for this specification; the proposal remains prepared_not_applied.
- Merge decision: do not merge until the repaired matrix passes and all six required checks pass on the exact final PR head, with the branch current and mergeable.

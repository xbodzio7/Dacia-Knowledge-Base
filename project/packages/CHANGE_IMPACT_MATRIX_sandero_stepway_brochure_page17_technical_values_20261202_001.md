# Change-impact matrix — Stepway brochure page-17 technical values

## Package identity

- Package: `sandero_stepway_brochure_page17_technical_values_20261202_001`
- PR: #982
- Base SHA: `bf68ff5ff2b08da4b379eafa9bbcef2b40dc8973`
- Candidate head SHA: `a7edd8504856483552a369b18fa53b52234a58ae` (pre-repair; revalidate after repair)
- Change owner: DKB maintainer
- Source/evidence IDs: `src_pl_sandero_stepway_brochure_20260202`; PDF SHA-256 `800e6e6df78e55e9fd3ac270dd5df26447c82830c92ced112ee83c3b44595d48`; printed page 17; injection candidate `87406586fce74b615f827facc15054d0be6ed2fdf0df8ebca0a093ac019ec124`; minimum-mass candidate `142dcad00906e420e554f558092509354e221a4a255e777e1a3394f8923b4968`

## Change inventory

| Entity type | Exact IDs | Added | Changed | Removed | Evidence / reason |
|---|---|---:|---:|---:|---|
| Models | `sandero_stepway_iii` | 0 | 0 | 0 | Existing model reused |
| Versions | Essential, Expression, Extreme | 0 | 0 | 0 | Existing versions reused |
| Configurations | Five source-linked Eco-G 120 manual/automatic configurations | 0 | 0 | 0 | Exact source relationships reused |
| Sources | `src_pl_sandero_stepway_brochure_20260202` | 0 | 0 | 0 | Existing archived brochure and SHA reused |
| Source mappings | Existing IDs 169–173 | 0 | 0 | 0 | No source mapping mutation |
| Scalar import specifications | `injection_type` (10 rows); `minimum_kerb_weight` (5 rows) | 2 | 0 | 0 | Prepared only; no master rows applied |
| Master observations | Proposed IDs 8985–8999 | 0 | 0 | 0 | No master CSV mutation |

## Change-impact matrix

| Area | Required evidence | Result (PASS / FAIL / N/A) | Evidence (command: ... / artifact: ...) | Notes / unresolved items |
|---|---|---|---|---|
| Canonical registries | Exact IDs and referential integrity | PASS | artifact: data/master/source_configurations.csv | Observed: source ID 26 links exactly to the five Stepway Eco-G 120 configurations in scope; source SHA/date/status and both attribute contracts were read from the canonical registries |
| Configuration inventory | Active/inactive classification and source-backed applicability | PASS | artifact: project/packages/sandero_stepway_page17_technical_values_20261202_001/proposed_import_specs/sandero-stepway-page17-injection-type-20260202.json | Observed: the two specs cover exactly five linked configurations; injection is split into petrol/direct and LPG/port-injection values, while minimum mass is 1194 kg for three manuals and 1222 kg for two automatics |
| Portfolio summaries | Derived counts reconcile with emitted records | N/A | artifact: project/state.json | No master observations or portfolio entity counts are changed; the specs are declarative and remain unapplied |
| Comparison scopes | Supported inclusion and reconciled pair/scope totals | N/A | artifact: project/state.json | No comparison-scope definitions, completeness decisions or pair totals are modified |
| Reports | Direct/transitive consumers reviewed; findings re-evaluated | N/A | artifact: project/SESSION_CONTINUITY.md | No generated analytical report is regenerated or modified; the page-17 visual crosswalk and remaining ambiguity boundary are recorded in the session checkpoint |
| Exports and release assets | Model/version/configuration coverage and deterministic outputs | N/A | artifact: project/state.json | No release asset, export schema or published data product is changed |
| Historical tests | Package-owned fixtures unchanged and passing | N/A | artifact: tests/test_configuration_value_import_specs.py | Exact test contract is added but has not yet been executed in this environment; exact-head Quality CI must establish PASS |
| Tooling | Isolated package/importer tests; no real remote access | N/A | artifact: tools/import_configuration_values.py | The proposals conform to the scalar-import schema but are stored outside the active import-spec registry until an authorized apply package is ready. The regression test simulates sequential ID allocation only in a temporary copy; source-PDF hash/text verification and canonical importer application have not been executed here, and no direct master-CSV editing is permitted |
| Generated documentation | Canonical generators and baseline checks pass | N/A | artifact: project/state.json | No canonical generated summary or documentation baseline is changed by the declarative specs; baseline validation remains an exact-head CI gate |
| CI | Required checks pass on exact final head SHA | N/A | command: python tools/change_impact_matrix.py --base-ref origin/main --head-ref HEAD | This matrix is prepared before CI. Do not treat this N/A as acceptance; all six required checks must pass on the final PR head |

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

**Applicability note:** This PR adds two declarative scalar import specifications and a bounded regression test only. It does not modify master CSVs, source registry, state, report registry, comparison scopes, generated documentation, release assets or importer implementation. The importer supports source-hash and source-page text checks, but those checks have not yet been executed for these two proposals.

## Failure classification

| Failure | Category (product / stale report / brittle test / fixture leak / environment / external service) | Evidence inspected | Corrective action | Re-run result |
|---|---|---|---|---|
| The prior candidate ledger attached the minimum-mass continuation fragment to maximum-kerb-weight signatures and therefore marked the candidate unresolved | evidence-link ambiguity | `data/reporting/sandero_stepway_technical_page17_ambiguity_review.json`; page-17 visual crosswalk recorded in `project/SESSION_CONTINUITY.md` | Keep the original unresolved candidate review unchanged; use a separate authored visual crosswalk to distinguish the minimum-mass row from the maximum-mass row and preserve the original candidate ID as provenance | Pending exact-head review; do not treat the original candidate status as rewritten |
| Importer execution is unavailable through the connected GitHub workflow tools | environment / execution capability | `tools/dkb.py`; `tools/import_configuration_values.py`; current connected GitHub action inventory | Prepare specs and tests only; do not bypass the supported importer by editing master CSVs | Not executed; importer apply/verify remains a separate action-required step |

Do not mass-update expected counts or refresh report fingerprints until the changed records and their ownership have been inspected.

## Closure

- Proposed observations: IDs 8985–8994 (10 fuel-specific injection values) and 8995–8999 (5 minimum-mass values); none are applied.
- Existing evidence reused: five exact source-configuration links; TCe 110 minimum-mass observations of 1095 kg remain untouched; 2026-08-09 configurator PDF values remain separate dated observations.
- Deferred: any source-page candidate fragments outside the two visually cross-checked rows; no projection to TCe 110 or Hybrid 155; no source lifecycle promotion.
- Final tested head SHA: pending.
- Required checks: Python 3.10, Python 3.13, Python 3.14, Package workflow / Windows, Repository state / project-state --check, Generated documentation / documentation-baseline --check.
- Unresolved findings: importer apply/verify and registered-PDF hash/text validation have not been executed; original candidate reports remain unchanged.
- Merge decision: do not merge until the test and matrix pass on exact final head, all six required checks succeed, and branch is current and mergeable. No branch protection changes.


## CI failure analysis and corrective change

The first exact-head CI attempt exposed a registry-boundary defect in the proposal packaging, not a defect in the source values:

- The two unapplied proposals were placed in `data/imports/configuration_values/`, whose shared contract means every file is an active, already-applied import. This caused the shared import-spec test to expect 15 rows in master and the repository's exact active-spec inventory to reject the additions.
- The second proposal starts at ID 8995 and must be planned after the first proposal's 10 rows have been applied. Planning both independently against the unchanged master (maximum ID 8984) correctly rejects the second ID range as non-contiguous.
- Because the two proposals inflated the active import-spec count from 238 to 240 without updating canonical state/generated documentation, Repository State and Documentation Baseline failed.

Correction: move both files to `project/packages/sandero_stepway_page17_technical_values_20261202_001/proposed_import_specs/`, outside the active import registry. Keep them declarative and unapplied. The package-specific checks are folded into the existing shared unittest method, preserving the canonical test count of 2056; sequential application is simulated only in a temporary copy of `data/master`, and the canonical master remains unchanged. This restores the active import registry count to 238 and avoids refreshing generated state for proposals that are not applied.

The first run also showed the initial standalone pytest-style package test was not included in unittest discovery. An intermediate unittest conversion exposed a test-baseline increase from 2056 to 2060. The final implementation removes that separate file and integrates its four groups of assertions into an existing `unittest.TestCase` method, so the Quality workflow executes the checks while preserving the canonical test count of 2056.

- Initial failing PR Quality run: #46984852332.
- Initial failing PR Repository Baselines run: #46984852195.
- Corrective branch head after this matrix update: pending final push/check.
- Re-run results: pending. Do not merge until all six required checks pass on the exact final head.


## Historical ID reallocation — 2026-12-08

The original proposed IDs 8985–8999 are superseded. Subsequent merged Stepway page-20 and page-8–15 imports occupy those earlier slots; the current master ends at ID 9014. A fresh natural-key check on the five exact source-linked Eco-G 120 configurations found all 15 page-17 observations still absent. The canonical contiguous allocation is therefore:

- `injection_type`: IDs 9015–9024 (10 observations; petrol/direct injection and LPG/port injection across the five source-linked configurations)
- `minimum_kerb_weight`: IDs 9025–9029 (5 observations; 1194 kg manual, 1222 kg automatic)

No source value, configuration scope, observation date or enum mapping changed. The shared unittest contract now reconstructs the historical pre-page-17 state by retaining the already imported 9000–9014 records and removing only the 9015+ suffix before replay. It also reconstructs the pre-page-19 availability state by removing the 10400+ suffix, preventing later imports from making historical replay brittle.

The approved Stepway import runner applies both page-17 specifications and the prepared page-19 availability specification in disposable staging. Its artifact remains review-only; no master rows are represented as applied until the allowlisted artifact outputs are copied into this PR branch and verified.

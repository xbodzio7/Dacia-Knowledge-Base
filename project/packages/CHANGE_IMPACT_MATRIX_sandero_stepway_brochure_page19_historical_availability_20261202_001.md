# Change-impact matrix — Stepway brochure page-19 historical availability

## Package identity

- Package: `sandero_stepway_brochure_page19_historical_availability_20261202_001`
- PR: #989
- Base SHA: `ea77bfc1c677372b75eef00b6540f75af3d07fd9`
- Candidate head SHA: `7f703f43946ad410c155b30fd39696786db7d757` (final exact-head validation: all six required checks passed)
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
| Availability master observations | 10 active proposed historical rows; five USB-C candidates excluded audit-only | 0 | 0 | 0 | Declarative specification only; not applied |
| Import specifications | `sandero_stepway_brochure_page19_historical_20260202.json` | 1 | 0 | 0 | Source-bounded proposal, application status prepared_not_applied |
| Tests | `tests/test_configuration_value_import_specs.py` | 0 | 1 | 0 | Existing shared unittest contract extended for page-19 source identity, active/excluded scope, negative cases and no-write guarantee |

## Change-impact matrix

| Area | Required evidence | Result (PASS / FAIL / N/A) | Evidence (command: ... / artifact: ...) | Notes / unresolved items |
|---|---|---|---|---|
| Canonical registries | Exact IDs and referential integrity | PASS | artifact: data/master/source_configurations.csv | Observed: the source is linked to exactly five Eco-G 120 configurations; no model, version, configuration, source or source-mapping rows are changed |
| Configuration inventory | Active/inactive classification and source-backed applicability | PASS | artifact: data/imports/configuration_attribute_availability/sandero_stepway_brochure_page19_historical_20260202.json | Observed: the proposal contains exactly 10 active dated availability records across two existing attributes, with five USB-C proposal objects retained separately as audit-only exclusions and the five exact source-linked configurations; it is not represented as applied master data |
| Portfolio summaries | Derived counts reconcile with emitted records | N/A | artifact: project/state.json | No canonical portfolio entities or master observations are changed; no portfolio summary regeneration is in scope before application |
| Comparison scopes | Supported inclusion and reconciled pair/scope totals | N/A | artifact: project/state.json | No comparison-scope definitions or pair totals are changed because the proposal remains unapplied |
| Reports | Direct/transitive consumers reviewed; findings re-evaluated | N/A | artifact: project/SESSION_CONTINUITY.md | No generated or historical report is modified; page-19 source differences and explicit non-imports are documented, and report refresh is deferred until a supported import exists |
| Exports and release assets | Model/version/configuration coverage and deterministic outputs | N/A | artifact: project/state.json | No export schema, release asset, build or publication is changed by a prepared-only availability proposal |
| Historical tests | Shared unittest discovery executes the page-19 contract | PASS | artifact: tests/test_configuration_value_import_specs.py | Observed: Python 3.10, Python 3.13 and Python 3.14 required checks passed on exact final PR #989 head `7f703f43946ad410c155b30fd39696786db7d757`; Python 3.10/3.13 unit tests and Python 3.14 full quality gate succeeded |
| Tooling | Isolated package/importer tests; no real remote access | N/A | artifact: tools/import_sandero_stepway_brochure_page19_historical_availability.py | The source-hash-checked importer is implemented with read-only `--plan` and `--check` modes plus a separately gated `--apply`; no `--apply` or live import was executed in this PR |
| Generated documentation | Canonical generators and baseline checks pass | PASS | artifact: project/state.json | Observed: Generated documentation / documentation-baseline --check passed on exact final PR #989 head `7f703f43946ad410c155b30fd39696786db7d757`; canonical state remains unchanged |
| CI | Required checks pass on exact final head SHA | PASS | command: GitHub Actions check-runs for exact HEAD `7f703f43946ad410c155b30fd39696786db7d757` | Observed: all six branch-protection checks passed on the exact final PR #989 HEAD; PR remains Draft and unmerged pending explicit Project Owner approval |


| Follow-up CI failure: deleted test module was still parsed by the shared-master guard | CI tooling / deleted-file handling | Quality run #46991420858, Python 3.14 job #143859196355, step `Reject brittle shared-master test contracts` | Update `tools/check_shared_master_test_contracts.py` to inspect only changed test paths that still exist in the candidate tree; add a self-test for deleted paths | Corrected guard implementation committed; exact-head CI rerun pending |


| Follow-up CI failure: importer used non-existent configuration field names | Importer / canonical master schema | Quality run #46991655323, Python 3.10/3.13 unit tests and Python 3.14 full quality gate | Change validation to use `powertrain_label` and `transmission_type`, matching `data/master/configurations.csv` header; keep exact values and scope checks | Corrected in commit `0e705f749c64c33ad9bdfd2a8e16dba13b43e236`; exact-head CI pending |


| Follow-up CI failure: assertion expected string IDs while importer plan returns integers | Shared unittest / plan API contract | Quality run #46993012538; Python 3.10/3.13 `Run unit tests`, Python 3.14 `Run full quality gate` | Compare planned IDs using integer range `list(range(10400, 10415))`, matching the importer's typed plan records | Corrected in commit `6d83a4901607c21a61d144a4746859952aaab856`; exact-head CI pending |

| Exact-head CI matrix validation | Matrix parser accepts only PASS / FAIL / N/A for each result | CI contract | Quality run #47173526201, Python 3.14 job #144493055609, step `Enforce change-impact matrix for source and master-data changes` | The matrix contained the non-canonical result `PASS (implementation pending exact-head CI)`; canonical test runs passed on Python 3.10 and 3.13, so the result was normalized to `PASS` with precise evidence and Python 3.14 execution limitation recorded | Pending exact-head CI rerun |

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

**Applicability note:** This PR adds a bounded declarative proposal, a source-hash-checked importer and read-only regression coverage. It does not mutate master observations, portfolio summaries, comparison scopes, generated reports, exports, release assets or package lifecycle state. The importer has not been run with `--apply`; checklist items concerning unchanged surfaces are scope/negative-boundary reviews, not claims that those operations were executed.

**Additional integrity safeguard:** Active and excluded proposal IDs are bound to their exact configuration/attribute natural keys; existing master rows must retain the same ID-to-key mapping. Regression tests reject active, excluded and stored-master ID swaps. This package-specific safeguard supplements, and does not alter, the ten-item shared test-contract template.

## Failure classification

| Failure | Category (product / stale report / brittle test / fixture leak / environment / external service) | Evidence inspected | Corrective action | Re-run result |
|---|---|---|---|---|
| Initial PR head failed because the matrix filename did not follow the canonical uppercase package convention | CI contract | Quality run #46976249158, Python 3.14 log on the initial head | Rename the file to `CHANGE_IMPACT_MATRIX_sandero_stepway_brochure_page19_historical_availability_20261202_001.md` | Corrected filename is recognized on head `7eb550ae44662fb286ed54321486ab297bec7cc8` |
| Corrected PR head failed because the matrix omitted required sections, ten impact areas and the exact checked test-contract checklist | CI contract | Quality run #46976371837, Python 3.14 job #143805067096 | Complete this matrix against the repository template; retain the explicit unapplied-data and separate CI-gate boundaries | Pending exact-head Quality rerun |

Do not mass-update expected counts or refresh report fingerprints until the changed records and their ownership have been inspected.

## Closure

- Active proposed observations: 10400–10409 (10 rows). Excluded audit-only USB-C candidates: 10410–10414 (five original objects); none is importable. No master rows added or changed.
- Reused: exact five source-configuration relationships and existing attributes/status vocabulary.
- Deferred: Media Nav Live internal contradiction; alternate centre-console representation; all later dated cennik observations remain separate.
- Final tested head SHA: `7f703f43946ad410c155b30fd39696786db7d757`; all six required checks passed on this exact SHA.
- Required checks: Python 3.10, Python 3.13, Python 3.14, Package workflow / Windows, Repository state / project-state --check, Generated documentation / documentation-baseline --check.
- Unresolved finding: rear USB-C component scope remains owner-unresolved and excluded from import. The 10-row proposal remains prepared_not_applied.
- Merge decision: all six required checks have passed on the exact final PR head and the branch is current/mergeable; keep the PR Draft and unmerged until the Project Owner explicitly approves.


## Follow-up implementation — dedicated availability importer (2026-12-03)

- Test-discovery correction: the original `tests/test_sandero_stepway_brochure_page19_historical_availability_20261202.py` contained a top-level test function, while the repository's Quality workflow uses `python -m unittest discover`. That function was therefore not executed by the canonical test command. The file has been removed and its essential source/scope/plan assertions folded into the existing `ConfigurationValueImportSpecTests.test_specs_use_registered_source_configuration_pairs` method. The canonical test-method count remains 2056.

- Follow-up branch: `tools/stepway-page19-availability-importer-20261203`, based on current main `4e7dde3b7dc24ccda512f95951abedd359e66e36`.
- Added `tools/import_sandero_stepway_brochure_page19_historical_availability.py`.
- The importer provides `--plan`, `--apply` and `--check` modes. It verifies the archived PDF SHA-256, registered source identity, exact five source/configuration links, active configuration/version/powertrain/gearbox scope, active boolean attributes, active availability vocabulary, all 10 active page-19 row/grade states; excluded USB-C candidates are separately validated, explicit non-import decisions, duplicate natural keys/codes/IDs and the current master ID suffix.
- `--apply` writes through a temporary CSV followed by atomic replacement, then calls the strict post-write check. It refuses a partial or conflicting prior import and does not overwrite later dated observations.
- Extended the existing `tests/test_configuration_value_import_specs.py` shared unittest method to call the importer's read-only planning contract, assert the 10 active proposed IDs/two attributes and five excluded audit-only USB-C candidates and verify the canonical availability master remains byte-for-byte unchanged. No new test method was added, preserving the 2056-test baseline.
- This is an importer implementation and CI contract, **not an executed import**. No master CSV, source registry, `project/state.json` or generated report was changed. The 10 active observations remain unapplied; five USB-C proposals remain excluded and audit-only.
- Validation status: exact-head CI pending. No claim is made that the importer has executed against the live master or that the 15 rows have been applied.
- Next: inspect the complete branch diff, open a focused PR, require all six checks on the exact final head, then retain the application boundary until an authorized supported execution path is available.


### PR #983 tracking

- PR [#983](https://github.com/xbodzio7/Dacia-Knowledge-Base/pull/983) is open on branch `tools/stepway-page19-availability-importer-20261203`, based on main `4e7dde3b7dc24ccda512f95951abedd359e66e36`.
- Initial PR head: `a93f1b35ef25f6c86c98504526bcc5bc1018b864`; the final head must be re-read after this checkpoint update.
- Exact-head CI is pending; no merge-readiness claim is made.
- PR #983 is an importer implementation only. The 15 observations remain unapplied; the source lifecycle and canonical package remain unchanged.


## Owner decision — USB-C exclusion hardening (2026-12-03)

- The Project Owner has not resolved whether the page-19 "Tylne gniazda USB-C" item describes ports, a console assembly or a multimedia-system component. It must not be imported or assigned to an attribute.
- The active proposal is narrowed to exactly 10 records, IDs 10400–10409, for `heated_front_seats` and `media_display_system` across the five source-linked Eco-G 120 configurations.
- The five original USB-C proposal objects, IDs 10410–10414, are preserved byte-for-byte at the field/value level under `excluded_proposal_records`; they are audit-only, excluded from the active plan and are not master observations.
- Exclusion reason: `owner_unresolved_component_scope`. The importer validates the complete five-record set, exact original IDs/natural keys/source/date/status/notes, exact exclusion metadata, and rejects USB-C in active records or excluded IDs in the active plan.
- Shared unittest contract verifies the exact 10-row plan, exact five exclusions, tamper/missing/duplicate/active-USB-C/ID-reuse negative cases, and byte-for-byte non-mutation of the canonical availability master.
- No import, `--apply`, workflow dispatch, master CSV change, source registry change or `project/state.json` transition is part of this PR.


### Exact-head review hardening — ID-to-natural-key integrity (2026-12-03)

- Code review found that checking the active/excluded ID ranges as sets did not prove that each ID remained attached to its original configuration/attribute natural key.
- The importer now enforces the explicit active ID map (10400–10409) and excluded USB-C ID map (10410–10414) by configuration/attribute; a swap between records is rejected even when the overall ID set is unchanged.
- When the observations are already present in the master, the importer now verifies the ID-to-natural-key mapping rather than comparing only the sorted ID set.
- The existing shared unittest contract now includes active-ID swap, excluded-ID swap and stored-master ID-swap negative cases. The canonical availability master remains byte-for-byte unchanged.
- This is contract hardening only. No `--apply`, data import, master mutation, state transition or branch-protection change was performed. Exact-head CI is pending for head `25b51bce4e5bec5c28e13f21f36a53230cde7400`.


### Exact-head CI follow-up — PR #989 (2026-12-03)

- PR #989 head `69b4bcce8afc2264b5110631319b2c50796465dd` is open, draft, unmerged, and contains current `main` base `ea77bfc1c677372b75eef00b6540f75af3d07fd9`.
- Required checks passed: Python 3.10, Python 3.13, Package workflow / Windows, Generated documentation / documentation-baseline --check, Repository state / project-state --check.
- Python 3.14 failed before running tests because the matrix parser rejected the non-canonical Historical tests result text. The matrix wording has been corrected to the supported `PASS` value, supported by successful Python 3.10 and 3.13 unit-test execution on this exact head; Python 3.14 test execution remains to be confirmed on the rerun.
- No import or `--apply` was executed. No master data, `project/state.json`, source registry, workflows, branch protection, or merge state was changed by this correction.
- Next: rerun exact-head CI after this matrix-only correction; require all six checks to pass before any review-readiness decision. Merge still requires explicit Project Owner approval.


### Exact-head CI follow-up — matrix evidence correction (2026-12-03)

- Python 3.14 job #144499029041 passed project-state transition self-test and project-state validation, then rejected the matrix because its historical-test evidence field combined an artifact path and workflow-run text, and because the Notes field lacked the required `Observed:` prefix.
- The matrix now uses the exact changed test file as its evidence artifact and records the observed Python 3.10/3.13 unit-test result in Notes with the required prefix. The test inventory row now references the actual shared unittest file; the tooling row reflects the implemented importer and explicitly states that no apply was run.
- This is documentation/CI-contract correction only. No tests were run manually, no import was applied, and no master data, state, source registry, workflows, branch protection or merge state was changed.
- Exact-head CI rerun required; Python 3.14 remains unaccepted until its full Quality job succeeds.


### Final exact-head CI verification — PR #989 (2026-12-03)

- Exact PR head: `7f703f43946ad410c155b30fd39696786db7d757`; base/main: `ea77bfc1c677372b75eef00b6540f75af3d07fd9`.
- Required checks on that exact head: Python 3.10 PASS; Python 3.13 PASS; Python 3.14 PASS; Package workflow / Windows PASS; Repository state / project-state --check PASS; Generated documentation / documentation-baseline --check PASS.
- Python 3.14 completed the full Quality gate, including matrix validation, static checks, repository preflight and generated reporting artifacts. Python 3.10 and 3.13 completed unit and orchestration tests.
- The branch is 0 commits behind the recorded main base and GitHub reports it mergeable. The PR remains Draft/open/unmerged; no import, `--apply`, master-data mutation, `project/state.json` change or branch-protection change was performed.
- This final status supersedes earlier dated notes in this matrix that describe exact-head CI as pending or Python 3.14 as failed. Those notes are retained as chronological failure history.
- Merge remains prohibited until explicit Project Owner approval.

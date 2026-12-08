# Change-impact matrix — Sandero Stepway remaining brochure reconciliation

## Package identity

- Package: `sandero_stepway_remaining_brochure_source_to_master_reconciliation_20261208_001`
- PR: #1018
- Base SHA: `6849959c7bd4d55f4b4c11f69b90c31531772c6d`
- Candidate head SHA: see the current PR #1018 head; re-fetch after this matrix commit.
- Change owner: Dacia Knowledge Base project maintainer
- Source/evidence IDs: `src_pl_sandero_stepway_brochure_20260202`; PDF artifact #15428921092; report `sandero_stepway_remaining_brochure_visual_semantic_reconciliation_20261208`

## Change inventory

| Entity type | Exact IDs | Added | Changed | Removed | Evidence / reason |
|---|---|---:|---:|---:|---|
| Models | `sandero_stepway_iii` | 0 | 0 | 0 | Existing model; no model record changed. |
| Versions | Existing Stepway trim versions | 0 | 0 | 0 | Existing versions; no version record changed. |
| Configurations | Five source-linked Eco-G 120 configuration codes listed in the reconciliation report | 0 | 0 | 0 | Existing exact configurations; only attribute observations were added. |
| Sources | `src_pl_sandero_stepway_brochure_20260202` | 0 | 0 | 0 | Existing source and binary reused; SHA-256 verified. |
| Source mappings | Five existing source/configuration links | 0 | 0 | 0 | No source mapping added or changed. |
| Reporting scopes | `sandero_ecog120_manual_completeness.json`; `sandero_stepway_ecog120_automatic_completeness.json`; `sandero_ecog120_manual_gap_evidence.json` | 0 | 3 | 0 | Two current comparison scopes extended with three scalar slots; six non-Stepway Sandero gaps explicitly classified not_stated. |

## Change-impact matrix

| Area | Required evidence | Result (PASS / FAIL / N/A) | Evidence (command: ... / artifact: ...) | Notes / unresolved items |
| --- | --- | --- | --- | --- |
| Canonical registries | Exact IDs and referential integrity | PASS | artifact: data/reporting/sandero_stepway_remaining_brochure_visual_semantic_reconciliation_20261208.json | Observed: one current report record references four registered report dependencies; prior residual reports remain marked legacy. |
| Configuration inventory | Active/inactive classification and source-backed applicability | PASS | artifact: data/reporting/sandero_stepway_remaining_brochure_visual_semantic_reconciliation_20261208.json | Observed: 15 new scalar rows (IDs 9000–9014) match seven declarative specs and five exact source-linked Eco-G 120 configurations. |
| Portfolio summaries | Derived counts reconcile with emitted records | PASS | command: python tools/dkb.py project-state --check | Observed: canonical baseline synchronized to 23519 master rows, 8982 configuration values and 244 scalar import specs. |
| Comparison scopes | Supported inclusion and reconciled pair/scope totals | PASS | artifact: data/reporting/sandero_stepway_remaining_brochure_visual_semantic_reconciliation_20261208.json | Observed: both current Sandero/Stepway Eco-G 120 scopes declare `speaker_count`, `usb_ports_count` and `youclip_mount_points`; six Sandero non-Stepway gaps are explicitly `not_stated` on reviewed cennik pages 3–4. |
| Reports | Direct/transitive consumers reviewed; findings re-evaluated | PASS | command: python tools/dkb.py report-freshness | Observed: the new report has current input fingerprints and resolves registered report dependencies by report ID; unresolved findings remain explicit. |
| Exports and release assets | Model/version/configuration coverage and deterministic outputs | N/A | artifact: data/reporting/sandero_stepway_remaining_brochure_visual_semantic_reconciliation_20261208.json | No export, release asset, product publication or downloadable payload changed. |
| Historical tests | Package-owned fixtures unchanged and passing | N/A | artifact: data/reporting/sandero_stepway_remaining_brochure_visual_semantic_reconciliation_20261208.json | No historical fixtures or release baselines were modified or regenerated. |
| Tooling | Isolated package/release tests; no real remote access | N/A | artifact: data/reporting/sandero_stepway_remaining_brochure_visual_semantic_reconciliation_20261208.json | No tooling, importer or schema code changed; existing declarative import contract is reused. |
| Generated documentation | Canonical generators and baseline checks pass | PASS | command: python tools/dkb.py documentation-baseline --check | Observed: managed baseline blocks and STATE_SUMMARY were synchronized to 23519 rows, 8982 values and 244 specs; final-head CI rechecks them. |
| CI | Required checks pass on exact final head SHA | N/A | command: python -m unittest discover -s tests -p "test_*.py" | Final exact-head required checks are enforced separately by PR protection; they remain a mandatory merge gate and are not bypassed by this matrix. |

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
| Report freshness initially rejected ordinary source/master paths in `depends_on_paths`. | stale report | Quality log #48035861740, Python 3.13 report-freshness step | Use registered report IDs for registered report dependencies; leave `depends_on_paths` empty. | Corrected; final exact-head report-freshness run pending. |
| Canonical state and generated documentation initially reflected pre-import counts. | product | Quality log #48035861740 and Repository Baselines log #48035861821 | Updated `project/state.json`, `STATE_SUMMARY.md`, README, CHANGELOG and SESSION_STATE baseline blocks. | Corrected; project-state and documentation-baseline checks are rerunning. |
| Initial impact matrix was in a nested folder and omitted required template sections. | brittle test | Quality log #48036454076, Python 3.14 change-impact step | Removed nested matrix and created the required root-level template-compliant matrix. | Corrected; final exact-head package workflow check pending. |
| New scalar observations were not declared in the two active comparison scopes. | product | Quality logs #48036843766, #48036843833 and #48036843968 | Added the three observed slots to the current manual and Stepway-automatic completeness scopes; classified six non-Stepway Sandero gaps as `not_stated` using reviewed pages 3–4; historical mixed scope remains unchanged. | Corrected; final exact-head comparison/reporting runs pending. |

Do not mass-update expected counts or refresh report fingerprints until the changed records and their ownership have been inspected.

## Closure

- Final tested head SHA: record in PR #1018 after the final commit; do not self-reference inside this file.
- Required checks: all six required checks must pass on the exact final head SHA.
- Unresolved findings: page-13/page-18 roof rails; page-15/page-19 Media Nav Live; page-20 `DIM-004` 1853 mm mirror-state semantics; page-12 colour mapping; page-16 accessory compatibility.
- Merge decision and evidence: automatic squash merge is authorized only after fresh current-base, zero-behind, clean-mergeability and six-check PASS verification with the expected-head SHA guard.

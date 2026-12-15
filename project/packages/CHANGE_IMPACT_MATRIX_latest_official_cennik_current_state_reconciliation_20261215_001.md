# Change-impact matrix — latest official cennik current-state reconciliation

## Package identity

- Package: `latest_official_cennik_current_state_reconciliation_20261215_001`
- PR: #1104
- Base SHA: `9e19adc4a36eb7d77b3c8c76be68f4dab129aa16`
- Candidate head SHA: re-fetch exact PR head after the final commit
- Change owner: DKB autonomous maintainer
- Scope: current Polish MY26 cenniks for Sandero/Sandero Stepway, Duster, Jogger, Bigster, Spring and Striker.

## Change inventory

| Entity type | Exact IDs / paths | Added | Changed | Removed | Evidence / reason |
|---|---|---:|---:|---:|---|
| Master vehicle facts | `configuration_prices.csv`, `configuration_attribute_values.csv`, `configuration_attribute_availability.csv`, `configuration_attribute_value_ranges.csv` | 0 | 0 | 0 | No vehicle fact is imported in this process/priority PR; existing current-source facts are reused. |
| Source registry metadata | `data/master/sources.csv` rows 122, 124, 125, 126, 130, 131 | 0 | 6 notes | 0 | Correct stale Jogger/Duster/Bigster/Striker source notes; no source IDs, paths, hashes, statuses or master facts changed. |
| Temporal source selector | `data/source_intake/official_cennik_source_priority_20261215.json` | 1 | 0 | 0 | Declares six current source editions and 21 historical source records; historical archive gaps are non-blocking. |
| Package manifest | `project/packages/latest-official-cennik-current-state-reconciliation-20261215.md` | 1 | 0 | 0 | Defines current-edition-first source-to-master reconciliation, no-repeat boundaries and exact acceptance criteria. |
| Canonical state | `project/state.json` | 0 | 1 next-package selection | 0 | Replans from Duster Mini brochure inventory to current cennik reconciliation by explicit Project Owner instruction. |
| Tests | `tests/test_official_cennik_source_priority.py` | 5 test cases | 0 | 0 | Guards six current source identities, archive paths/hashes, 21 historical roles and the Duster October missing-SHA non-blocking rule. |
| Operating documentation | `project/START_HERE.md`, `project/DATA_COMPLETION_ACCELERATION.md`, `project/SOURCE_ASSIMILATION_STANDARD.md` | 0 | 3 | 0 | Makes temporal roles, current-edition-first priority and reuse rules mandatory for future sessions. |
| Continuity | `project/SESSION_CONTINUITY.md`, `project/SESSION_STATE.md` | 0 | 2 | 0 | Supersedes the stale brochure-first queue pointer and records the owner priority change. |
| Generated baseline | `project/state.json`, `project/STATE_SUMMARY.md`, README/CHANGELOG/ROADMAP/SESSION_STATE managed blocks | pending | pending | 0 | Five added test cases change the live test count from 2,088 to 2,093. Regenerate through the governed Baseline Repair workflow; never hand-edit generated files. |

## Change-impact matrix

| Area | Required evidence | Result (PASS / FAIL / N/A) | Evidence | Notes / unresolved items |
|---|---|---|---|---|
| Canonical source registry | Current source codes, market, dates, paths and SHA-256 match exact source records | PASS | `data/master/sources.csv`; `data/source_intake/official_cennik_source_priority_20261215.json` | Six current sources are archived and hash-pinned. |
| Temporal source roles | Exactly one current source per model family; earlier editions historical | PASS | `tests/test_official_cennik_source_priority.py` | 21 earlier cennik source records are retained and explicitly marked historical. |
| Historical source safety | Old Duster 2026-10-01 missing SHA does not block current Duster 2026-11-02 | PASS | Temporal-priority manifest and test | Current Duster bytes are archived and SHA-verified. |
| Master data | No duplicate facts, accidental source-status changes or historical overwrites | PASS | `data/master/sources.csv`; master data files unchanged | Source registry status remains `active` because that field is lifecycle-only; temporal role is separate. |
| Package selection | Next package reflects latest cennik priority | PASS | `project/state.json`; package manifest | Duster Mini is deferred, not cancelled. |
| Reports and evidence | Existing extraction/review/import outputs reused; stale residual conclusion flagged for refresh | PASS | Six-family residual report and source-specific reports listed in package manifest | December 10 report is not treated as live until refreshed against current main, including the December 12 Bigster voltage import. |
| Product/UI implications | Current confirmation date distinguished from original price-change date | N/A | Package acceptance criteria | No UI code changes in this PR; this becomes a required product-display contract in the reconciliation/UI work. |
| Generated documentation | Canonical baseline counters and managed documentation synchronized | PENDING | Baseline Repair workflow on PR #1104 | Do not hand-edit README, CHANGELOG, ROADMAP, SESSION_STATE managed blocks, state summary or counters. |
| CI | Six required checks pass on the exact final PR head | PENDING | GitHub Actions exact-head runs | Merge remains blocked until all six checks pass and GitHub reports clean mergeability. |

## Test-contract review

- [x] Current source selection is machine-readable and deterministic.
- [x] Current source IDs, dates, repository paths and hashes are checked against `sources.csv`.
- [x] Current source archive files must exist inside the repository.
- [x] Historical source IDs must exist and cannot also be current.
- [x] The historical Duster 2026-10-01 missing hash is explicitly non-blocking.
- [x] The source registry lifecycle status is not overloaded as a temporal role.
- [x] Existing master facts and historical observations are not duplicated or overwritten.
- [ ] Baseline Repair and all six required checks pass on the final exact PR head.

## Failure classification

| Failure | Category | Evidence inspected | Corrective action | Re-run result |
|---|---|---|---|---|
| Generated documentation baseline drift | generated artifact / expected after state and test-count changes | Repository Baselines run #49623354607 | Run governed Baseline Repair for PR #1104 using the exact current head SHA; verify updated state counters and generated files | Pending owner dispatch |
| Change-impact matrix missing on first validation | package contract | Quality/Python 3.14 run #49623354635 | Add this package-scoped matrix in the same PR | Re-run required on the new exact head |

## Closure

- Current main/base: `9e19adc4a36eb7d77b3c8c76be68f4dab129aa16`.
- Current PR head: re-fetch before Baseline Repair and before merge.
- No PDF extraction, OCR, rendering, master-data import or historical source deletion occurred in this PR.
- Merge only after all six required checks pass on the exact final head, branch freshness is confirmed and mergeability is clean.

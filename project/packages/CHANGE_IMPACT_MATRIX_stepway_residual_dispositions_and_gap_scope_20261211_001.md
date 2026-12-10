# Change-impact matrix — Stepway residual disposition closure and next backlog selection

## Package identity

- Package: `stepway_residual_dispositions_and_gap_scope_20261211_001`
- PR: pending
- Base SHA: `71a34e0972fa55fcb36bccc58bd9e17db2026766`
- Candidate head SHA: pending
- Change owner: Dacia Knowledge Base project maintainer
- Source/evidence IDs: `src_pl_sandero_stepway_brochure_20260202`; reports `sandero_stepway_remaining_brochure_visual_semantic_reconciliation_20261208`, `dacia_my26_cennik_residual_coverage_refresh_20261210_001`; PR #1040; diagnostic run #48656574655, artifact #16459992102.

## Change inventory

| Entity type | Exact IDs | Added | Changed | Removed | Evidence / reason |
|---|---|---:|---:|---:|---|
| Models | Sandero Stepway III | 0 | 0 | 0 | Documentation-only disposition update. |
| Versions | Existing MY26 trims | 0 | 0 | 0 | No version records changed. |
| Configurations | Five brochure-linked Eco-G 120 configurations | 0 | 0 | 0 | No configuration records changed. |
| Sources | Existing Stepway brochure and 2026-11-02 Polish cennik | 0 | 0 | 0 | Existing registered sources reused. |
| Source mappings | Existing brochure/configuration links | 0 | 0 | 0 | No source mappings changed. |
| Reporting scopes | Existing 25 completeness scopes | 0 | 0 | 0 | No scope records changed; next package will assess scope coverage. |

## Verified residual dispositions

| Finding | Evidence reviewed | Current disposition | Master-data action |
|---|---|---|---|
| Roof rails, brochure pp. 13 and 18 | Page-18 trim-specific rows and existing Stepway master observations | Current canonical mapping is already represented: Essential plain roof rails; Expression/Extreme modular roof rails. Page-13 narrative remains a source-level wording conflict and is preserved as such. | None; do not overwrite existing rows. |
| Media Nav Live, brochure pp. 15 and 19 | Page-15 option wording; 2026-11-02 cennik p. 3; existing commercial-item/configuration rows 710–714 and 805–809 | Current-market status is optional: Essential standalone option unavailable; Expression standalone option 1,600 PLN; Extreme optional package 1,600 PLN with standalone option unavailable. Page-19 brochure matrix conflict is preserved. | None; do not mark as standard and do not write the six-speaker optional system as the base configuration. |
| DIM-004, brochure p. 20 | Existing page-20 semantic resolution report and observations 9030–9034 | 1853 mm = width with mirrors folded; 2012 mm = width with mirrors unfolded. | Already imported; no repeat. |
| Steering-wheel material | Four exact archived Stepway configurator PDF page-3 ledgers; merged PR #1040 | Eco-leather steering wheel for Expression/Extreme Eco-G 120 manual/automatic. | Already imported as IDs 9035–9038; no repeat. |
| Paint-colour mapping, p. 12 | Existing visual review and exact configurator captures | Deferred. Configurator evidence is not authorized for colour or surcharge imports under project source rules; brochure does not establish normalized crosswalk/current surcharge. | None. |
| Accessory compatibility/fitment, p. 16 | Brochure accessory descriptions and existing accessory catalogue | Deferred. Current MY26 compatibility and exact configuration fitment are not proven. | None. |

## Current missing-data diagnostic — scope warning

The Quality workflow diagnostic run #48656574655 produced artifact #16459992102 at 2026-12-10 21:55:26 UTC against main SHA `71a34e0972fa55fcb36bccc58bd9e17db2026766`. It is marked `needs_review` and is source-scoped, not a full-portfolio completeness result.

| Measure | Diagnostic value |
|---|---:|
| Active portfolio configurations | 105 |
| Unique configurations with completeness scopes | 95 |
| Active configurations without scopes | 4 |
| Explicitly excluded active configurations | 6 |
| Completeness scopes | 25 |
| Scoped configuration entries | 102 |
| Unique missing technical slots | 39 |
| Technical missing slots across scope entries | 41 |
| Unique missing equipment slots | 10 |
| Equipment missing slots across scope entries | 12 |
| Classified not-applicable slots | 0 |
| Candidate groups / exhausted groups / eligible candidates | 8 / 8 / 0 |

The 95 scoped configurations are not 95 of 105 with ten ordinary missing configurations: the four unscoped and six excluded configurations are separate populations requiring explicit treatment. The diagnostic's eight candidate groups are all `source_exhausted_not_stated`; do not repeat those searches or import unsupported values. The separate evidence and resolution-plan artifacts in that ZIP are dated 2026-06-26 and are not current.

## Change-impact matrix

| Area | Required evidence | Result (PASS / FAIL / N/A) | Evidence (command: ... / artifact: ...) | Notes / unresolved items |
|---|---|---|---|---|
| Canonical registries | Exact IDs and referential integrity | N/A | artifact: data/reporting/sandero_stepway_remaining_brochure_visual_semantic_reconciliation_20261208.json | No registry records changed; all referenced IDs are existing. |
| Configuration inventory | Active/inactive classification and source-backed applicability | PASS | artifact: project/state.json | Observed: the next package explicitly distinguishes 95 scoped, 4 unscoped and 6 excluded configurations within the 105 active portfolio. |
| Portfolio summaries | Derived counts reconcile with emitted records | N/A | artifact: project/state.json | No master data or derived aggregate changed in this documentation-only package. |
| Comparison scopes | Supported inclusion and reconciled pair/scope totals | PASS | artifact: project/state.json | Observed: 25 completeness scopes and 102 scoped entries are retained as diagnostic facts; no unsupported scope is silently added. |
| Reports | Direct/transitive consumers reviewed; findings re-evaluated | PASS | artifact: data/reporting/sandero_stepway_remaining_brochure_visual_semantic_reconciliation_20261208.json | Observed: page-20 DIM-004 and the four steering-wheel slots are closed by existing merged evidence; paint and accessory mappings remain deferred; brochure conflicts are preserved rather than inferred away. |
| Exports and release assets | Model/version/configuration coverage and deterministic outputs | N/A | artifact: project/state.json | No export or release asset changed. |
| Historical tests | Package-owned fixtures unchanged and passing | N/A | artifact: project/state.json | No tests or fixtures changed. |
| Tooling | Isolated package/release tests; no real remote access | N/A | artifact: project/state.json | No code or tooling changed. |
| Generated documentation | Canonical generators and baseline checks pass | N/A | artifact: project/state.json | Canonical state is updated; generated documentation will be checked by required CI. |
| CI | Required checks pass on exact final head SHA | N/A | artifact: project/state.json | Final exact-head validation is a merge gate; no checks are claimed as passed here. |

## Test-contract review

- [x] Mutable portfolio-wide counts are not copied into tests as unexplained literals.
- [x] No master-data values or exact counts are added to tests.
- [x] Existing package tests and scopes remain unchanged.
- [x] No new master records are asserted or imported.
- [x] No aggregate count is modified.
- [x] Historical snapshots are not regenerated.
- [x] Stale report status is disclosed; the current diagnostic remains `needs_review`.
- [x] No package lifecycle or remote-write tests are changed.
- [x] No negative-path fixtures are modified.
- [x] The documentation changes are bounded to the stated Stepway dispositions and next package selector.

## Failure classification

| Failure | Category (product / stale report / brittle test / fixture leak / environment / external service) | Evidence inspected | Corrective action | Re-run result |
|---|---|---|---|---|
| Current missing-data diagnostic is source-scoped and marked needs_review; four active configurations have no scope and six are explicitly excluded. | stale report / coverage boundary | artifact: diagnostic run #48656574655, artifact #16459992102 | Select a dedicated portfolio scope-expansion package; do not present 95 as full portfolio coverage. | Pending next package. |

## Closure

- Final tested head SHA: pending exact-head CI.
- Required checks: all six required checks on the exact final PR head.
- Unresolved findings: paint-colour mapping; accessory compatibility/fitment; full-portfolio diagnostic coverage and the 4 unscoped/6 excluded configuration populations.
- Merge decision and evidence: automatic merge only after all six required checks pass on the exact final head and the branch is current with main.

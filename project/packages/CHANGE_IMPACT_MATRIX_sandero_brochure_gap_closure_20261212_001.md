# Change-impact matrix — Sandero hatchback brochure residual gap closure

## Package identity

- Package: `sandero_brochure_gap_closure_20261212_001`
- PR: pending
- Base SHA: `fcd61a73cd0290d8b1ce8eebb5c7f4762b302f12`
- Candidate head SHA: pending after state, generated documentation and report closeout
- Change owner: DKB autonomous maintainer
- Source/evidence: `src_pl_sandero_brochure_20260202`; archived PDF SHA-256 `adee5017a405a22dffaca0555b47b84b718f2166534652c9863ba2f97f325f97`; printed pages 7, 13 and 14; physical PDF pages 8, 14 and 15; printed page 17/18 matrix pages reused only for applicability and optional-equipment boundaries.

## Change inventory

| Entity type | Exact IDs / paths | Added | Changed | Removed | Evidence / reason |
|---|---|---:|---:|---:|---|
| Master scalar observations | `youclip_mount_points`, `speaker_count`, `usb_ports_count`, IDs 9054–9065 | 12 | 0 | 0 | Four exact hatchback configurations; three YouClip, four standard Media Display speakers and three front USB-C ports per configuration |
| Master availability observations | `configuration_attribute_availability.csv` | 0 | 0 | 0 | Existing rear USB-C availability retained; no duplicate rear-port rows |
| Canonical attributes/configurations | Existing four Sandero Eco-G 120 Expression/Journey configurations and three active attributes | 0 | 0 | 0 | Existing configuration and attribute identities reused |
| Import specifications | Five Sandero brochure scalar JSON specs | 5 | 0 | 0 | One page/attribute spec per printed grade/source page; physical PDF page indexes retained in `source_page` |
| Source/configuration links | Four existing Sandero brochure links | 0 | 0 | 0 | Exact four links already exist; no duplicate relationships |
| Reports and registry | Sandero JSON/Markdown report and registry entry | 1 | 1 | 0 | Twelve accepted evidence records map one-to-one to twelve import rows; source remains partial_review |
| Tests | `tests/test_configuration_value_import_specs.py` | 0 | 1 | 0 | Existing test method asserts exact filenames, attributes, physical pages, configurations and values without increasing test-case count |
| Project documentation | State, generated state summary, baseline blocks, changelog, session continuity and this matrix | 1 | 5 | 0 | Baseline counters updated by exact +12 scalar rows and +5 import specs; generated documentation check remains a merge gate |

## Change-impact matrix

| Area | Required evidence | Result (PASS / FAIL / N/A) | Evidence (command: ... / artifact: ...) | Notes / unresolved items |
|---|---|---|---|---|
| Canonical registries | Exact source, attribute, configuration and source/configuration references | PASS | artifact: data/master/source_configurations.csv | Observed: the active brochure source, three active attribute contracts and all four exact Sandero hatchback source/configuration pairs exist; no registry identity was added. |
| Configuration inventory | Active/inactive classification and exact applicability | PASS | artifact: data/imports/configuration_values/sandero-page7-youclip-mount-points-20260202.json | Observed: five page-specific specs contain twelve rows across the four exact Eco-G 120 Expression/Journey manual/automatic configurations; no Stepway configuration is present. |
| Portfolio summaries | Derived counts reconcile with emitted records | PASS | artifact: data/reporting/sandero_brochure_gap_closure_20261212_001.json | Observed: twelve accepted evidence records map to twelve master rows; baseline increases by twelve scalar observations and five import specs only. |
| Comparison scopes | Supported inclusion and reconciled pair/scope totals | PASS | artifact: data/reporting/configuration_completeness.json | Observed: the global source-scoped spec now declares the three slots for the registered brochure source; the manual scope's six resolved cennik decisions were retired, and the automatic scope declares the same three slots for both automatic configurations. Original dated gap-review reports and the new evidence report preserve the history. |
| Reports | Direct/transitive consumers reviewed; findings re-evaluated | PASS | artifact: data/reporting/sandero_brochure_gap_closure_20261212_001.json | Observed: JSON/Markdown report pair is registered, metadata fingerprints the archived PDF, candidate ledger, source/configuration registries, master data and five specs; optional Media Nav and rear USB-C boundaries are explicit. |
| Exports and release assets | Model/version/configuration coverage and deterministic outputs | N/A | artifact: project/state.json | No export schema, release manifest or data-product artifact is changed by this bounded import. |
| Historical tests | Package-owned fixtures unchanged and passing | PASS | artifact: tests/test_configuration_value_import_specs.py | Observed: the existing import-spec contract test now asserts all five Sandero specs, their physical page indexes, exact four/two-configuration scopes and normalized values; test-case count is unchanged. |
| Tooling | Isolated import and completeness contracts | PASS | artifact: tools/import_configuration_values.py | Observed: the existing generic importer enforces source archive SHA, exact physical-page text, source/configuration links, ID ranges and master-row parity; no importer code was weakened or bypassed. |
| Generated documentation | Canonical generators and baseline checks pass | N/A | artifact: project/STATE_SUMMARY.md | State summary and four managed baseline blocks are synchronized to the exact +12/+5 deltas; final canonical documentation-baseline CI check is pending. |
| CI | Required checks pass on exact final head SHA | N/A | artifact: project/state.json | Exact-head PR checks have not yet run; merge remains blocked until all six required checks pass, the branch is current and GitHub reports clean mergeability. |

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
| Candidate ledger's physical PDF page index differed from the audit's printed page number | source semantics / provenance | `official_dacia_pdf_candidate_ledger.json`, `sandero-brochure-20260202-audit.md`, `tools/import_configuration_values.py` | Preserve both page numbers in evidence; use physical PDF page index in import-spec `source_page` because the importer extracts that physical page | Corrected in all five specs and report |
| Earlier candidate fragments were context-only and Media Nav Live could be confused with standard Media Display | source semantics | Existing page-18/page-19 review chunks and exact candidate IDs | Use Expression's standard Media Display text, Journey's explicit Expression+ inheritance, and the equipment matrix's separate optional six-speaker Media Nav row | Resolved for the twelve accepted facts; unrelated candidates remain untouched |
| Comparison/reporting workflows initially rejected the new observations because six manual gap decisions remained active, the automatic scope omitted the slots, and the global source-scoped completeness spec did not allow the brochure source | stale report / scope drift | Quality/Reporting run 49036165022; Configuration Selection Export run 49036164944; Versioned Data Product Release run 49036164910; Configuration Comparison HTML run 49036164956; Quality/Python 3.14 run 49036373537 | Retire the six resolved manual decisions, declare the three slots in the automatic scope and add the three source-scoped slots for `src_pl_sandero_brochure_20260202` to the global completeness spec; record all changes and input fingerprints in the package report | Corrected on branch; exact-head reruns pending |

## Closure

- Final tested head SHA: pending PR creation and exact-head CI.
- Required checks: Python 3.10; Python 3.13; Python 3.14; Package workflow / Windows; Generated documentation / documentation-baseline --check; Repository state / project-state --check.
- Unresolved: full brochure assimilation remains partial_review; this package does not claim complete page-by-page visual review.
- Merge decision: do not merge until the six required checks pass on the exact final head, the branch is zero commits behind main and mergeability is clean.

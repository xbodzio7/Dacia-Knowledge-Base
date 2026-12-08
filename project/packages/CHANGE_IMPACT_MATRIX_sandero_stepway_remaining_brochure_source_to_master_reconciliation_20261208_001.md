# Change-impact matrix — Sandero Stepway remaining brochure reconciliation

## Package identity

- Package ID: `sandero_stepway_remaining_brochure_source_to_master_reconciliation_20261208_001`
- Pull Request: #1018
- Base branch: `main`
- Base SHA: `6849959c7bd4d55f4b4c11f69b90c31531772c6d`
- Source: `src_pl_sandero_stepway_brochure_20260202`
- Source SHA-256: `800e6e6df78e55e9fd3ac270dd5df26447c82830c92ced112ee83c3b44595d48`

## Change inventory

- Added 14 scalar observations, IDs 9000–9013, for five exact source-linked Sandero Stepway Eco-G 120 configurations.
- Added six declarative configuration-value import specifications for `youclip_mount_points`, `usb_ports_count` and `speaker_count`.
- Registered the provenance-bearing remaining-brochure visual/semantic reconciliation report.
- Updated canonical baseline counters and generated state/documentation blocks.
- No schema, importer, workflow, branch-protection, release or comparison-scope code changed.

## Change-impact matrix

| Area | Impact | Result | Evidence | Notes / unresolved items |
| --- | --- | --- | --- | --- |
| Canonical registries | Added one report registry entry; source registry unchanged | PASS | artifact: data/reporting/sandero_stepway_remaining_brochure_visual_semantic_reconciliation_20261208.json | Observed: new report has four registered report dependencies; prior legacy reports remain marked legacy. |
| Configuration inventory | Added 14 exact scalar observations and six import specs | PASS | artifact: data/reporting/sandero_stepway_remaining_brochure_visual_semantic_reconciliation_20261208.json | Observed: IDs 9000–9013 reconcile exactly with six specs and five registered Eco-G 120 configurations. |
| Portfolio summaries | Updated canonical counters and generated state summary | PASS | command: python tools/dkb.py project-state --check | Observed: baseline records 23519 master rows, 8982 configuration values and 244 scalar import specs. |
| Comparison scopes | No comparison-scope files changed | N/A | artifact: data/reporting/sandero_stepway_remaining_brochure_visual_semantic_reconciliation_20261208.json | No comparison-scope definitions or comparison semantics changed. |
| Reports | Added a current visual/semantic report with provenance fingerprints | PASS | command: python tools/dkb.py report-freshness | Observed: report records current input fingerprints and resolves registered report dependencies by report ID. |
| Exports and release assets | No exports or release assets changed | N/A | artifact: data/reporting/sandero_stepway_remaining_brochure_visual_semantic_reconciliation_20261208.json | No release, export, package publication or downloadable product changed. |
| Historical tests | No historical fixtures or release baselines changed | N/A | artifact: data/reporting/sandero_stepway_remaining_brochure_visual_semantic_reconciliation_20261208.json | Historical snapshots and release baselines were left untouched. |
| Tooling | No tooling or schema files changed | N/A | artifact: data/reporting/sandero_stepway_remaining_brochure_visual_semantic_reconciliation_20261208.json | Existing canonical import tooling and contracts are reused without modification. |
| Generated documentation | Updated project state summary and managed baseline blocks | PASS | command: python tools/dkb.py documentation-baseline --check | Observed: README, CHANGELOG and SESSION_STATE baseline blocks now reflect the imported records; ROADMAP block remains unchanged because test count is unchanged. |
| CI | Existing quality, package, report and repository-baseline workflows cover the changed files | PASS | command: python -m unittest discover -s tests -p "test_*.py" | Observed: CI is validating the final exact PR head; all six required checks remain a separate mandatory merge gate. |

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

- Initial report-freshness failure: `depends_on_paths` incorrectly listed ordinary input files; corrected by using registered report IDs and an empty unregistered-report path list.
- Initial project-state/documentation drift: canonical baseline counters and generated documentation blocks were synchronized to the live master counts.
- Initial package-matrix failure: the matrix was first placed in a nested package directory and lacked the required contract sections; the nested file was removed and this root-level matrix now follows the exact validator template.
- No source-evidence, schema, import-contract or data-validation failure has been observed. Final exact-head CI results are still pending.

## Closure

- Preserve the page-13/page-18 roof-rail conflict, page-15/page-19 Media Nav Live conflict and page-20 `DIM-004` width ambiguity.
- Do not project these observations to TCe 110 or Hybrid 155 configurations.
- Do not alter `main` branch protection or required checks.
- Merge only after all six required checks pass on the exact final head SHA, the base is current, the branch is zero commits behind, mergeability is clean and the expected-head SHA guard is used.

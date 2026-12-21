# Change-impact matrix — verified Ollama source-text provenance receipt

## Package identity

- Package: `ollama_verified_input_artifact_receipt_20261221_001`
- PR: #1202
- Base SHA: `35355522a05b9d00aa4317eb2101c553d6db078a`
- Validated code/data head before this matrix-only closure update: `c9ea5b2fd6bad3de5ccfbf4abfd62951a0f5017e`
- Source: `src_pl_striker_price_my26_20261102`; original source-text artifact #14963738199 from run #45487054378
- Source PDF SHA-256: `d9e1e874ceaf2b65faf37650ad7be4b9a7c9710ee1d09cbdee5856c286e62d35`
- Verified archive SHA-256: `058dd3f3708ab4f887d4f0d0997837dae3952fbc6e093db147482fb448b09a5c`
- Scope: commit the exact trusted-main verification receipt and validate its use by local review-only Ollama candidate triage; no source PDF or master registry rows are changed.

## Change inventory

| Entity type | Exact IDs / paths | Added | Changed | Removed | Evidence / reason |
|---|---|---:|---:|---:|---|
| Source-intake provenance receipt | `data/source_intake/verified_input_bundle_receipts/striker_my26_20261102_artifact_14963738199.json` | 1 | 0 | 0 | Exact JSON emitted by successful trusted-main verifier run #50794316769; receipt SHA-256 `da4a63f7c6a7d309bb78fc828825df508c3132d401bc065e9434a473d639cdc6` |
| Candidate triage tooling | `tools/dkb_ollama_candidate_canonical_triage.py` | 0 | 1 | 0 | Optional canonical receipt validation; exact origin artifact and selected page-text hash/size matching; remains review-only |
| Regression tests | `tests/test_dkb_ollama_candidate_canonical_triage.py` | 0 | 1 | 0 | Existing test method extended to cover valid receipt, receipt integrity and page-hash mismatch; test method count unchanged |
| Documentation and state | `project/DKB_LOCAL_SEMANTIC_EXTRACTION.md`, `project/state.json`, `project/SESSION_CONTINUITY.md` | 0 | 3 | 0 | Records verified receipt and operational checkpoint; generated counters and master registries unchanged |
| Master data / configurations / prices / availability | All `data/master/*.csv` | 0 | 0 | 0 | No master-data writes or imports |

## Change-impact matrix

| Area | Required evidence | Result (PASS / FAIL / N/A) | Evidence (command: ... / artifact: ...) | Notes / unresolved items |
|---|---|---|---|---|
| Canonical registries | Source and configuration references remain exact | PASS | artifact: data/master/sources.csv | Observed: the receipt source code, PDF SHA-256, path, date and PL market match the existing Striker source registry row; no registry rows changed |
| Configuration inventory | Configuration scope and applicability are explicit | N/A | artifact: data/master/configurations.csv | No configuration identities, versions, applicability or source-configuration links are changed |
| Portfolio summaries | Derived totals and scopes reconcile | N/A | artifact: project/state.json | No portfolio-wide aggregate or model summary is changed; only the provenance workflow state is recorded |
| Comparison scopes | Comparison inputs and pairings remain valid | N/A | artifact: project/state.json | No comparison scope, pairing registry or comparison output is changed |
| Reports | Provenance, findings and direct dependencies are registered | PASS | artifact: data/source_intake/verified_input_bundle_receipts/striker_my26_20261102_artifact_14963738199.json | Observed: the receipt records the exact successful origin run, immutable artifact digest and eight page-text hashes; page 7 is newline-only and its existing diagram remains visual evidence |
| Exports and release assets | Export schemas and release artifacts remain compatible | N/A | artifact: project/state.json | No export schema, release asset or published data product is changed |
| Historical tests | Historical fixtures and frozen baselines remain isolated | PASS | artifact: tests/test_dkb_ollama_candidate_canonical_triage.py | Observed: receipt verification and mismatch cases extend an existing test method; no test count, historical snapshot or frozen release baseline is increased or regenerated |
| Tooling | Importer and package tooling contracts are preserved | PASS | artifact: tools/dkb_ollama_candidate_canonical_triage.py | Observed: the receipt validates repository/source/artifact identity and the selected local page hash; absent receipts remain declared-only; no importer spec or master write is created |
| Generated documentation | Canonical state and managed documentation are synchronized | N/A | command: python tools/dkb.py project-state --check | No generated counter or managed baseline block is changed by this package; the exact-head Repository Baselines check remains the authoritative gate |
| CI | Workflow definitions and exact-head required checks are reviewed | N/A | command: python tools/change_impact_matrix.py --base-ref origin/main --head-ref HEAD | No workflow definition is changed; exact-head Quality and Repository Baselines checks remain mandatory merge gates and closure stays open until all six required checks pass |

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
| Source-intake receipt added without the mandatory impact matrix | CI / change-impact contract | Quality run #50795082665, Python 3.14 job #156754903693 | Added this package-specific matrix with all ten impact areas, exact evidence paths and the required checked test-contract items | Pending exact-head CI rerun |

## Closure

- Validated code/data head before this matrix-only update: `c9ea5b2fd6bad3de5ccfbf4abfd62951a0f5017e`.
- Origin artifact #14963738199 was independently downloaded and its ZIP SHA-256 matched the GitHub artifact API digest before extraction in trusted-main run #50794316769.
- The receipt is an exact copy of the verifier output; its canonical receipt SHA-256 is `da4a63f7c6a7d309bb78fc828825df508c3132d401bc065e9434a473d639cdc6`.
- The local triage change only marks provenance verified when the canonical receipt is supplied and the selected page-text bytes match exactly; without a receipt it remains declared-only.
- No PDF extraction/rendering, importer execution, master CSV mutation, configuration/price/availability change or branch-protection change is performed.
- All candidates remain review-only and non-importable. Human evidence review and the existing AE importer gates remain mandatory.
- Merge decision: do not merge until the complete exact-head CI matrix is green and no blocking review threads remain.

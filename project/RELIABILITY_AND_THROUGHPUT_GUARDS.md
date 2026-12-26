# DKB Reliability and Throughput Guardrails

**Status:** mandatory operational design and implementation register  
**Introduced:** 2026-12-12  
**Applies to:** source review, imports, generated artifacts, GitHub Actions, CI, package selection and session handoffs.

This document turns recurring failure modes into a single map of enforceable controls. It supplements, and does not replace, `SESSION_FAILURE_PREVENTION.md`, `QUALITY_AND_SOURCE_VALIDATION_PROTOCOL.md`, `GENERATED_ARTIFACT_FRESHNESS_GUARDRAILS.md` and `SESSION_CONTINUITY.md`.

## 1. Control principles

1. A safeguard is considered **implemented** only when a repository mechanism enforces it and a regression test or required CI gate covers it.
2. A documented rule without enforcement is **policy only**. A proposed mechanism is **not implemented** and must not be reported as completed.
3. A package, source review or extraction is complete only when its durable repository output exists. Conversation notes and ephemeral artifacts are navigation hints, not project records.
4. Every metric about data growth must count records actually added to canonical master data, separately from candidate facts, evidence notes, report rows, source links and documentation edits.
5. Preserve the six required PR checks, current-base requirement, branch protection and read-only PR validation. Never trade correctness for throughput.

## 2. Existing enforced controls — reuse, do not duplicate

| Failure mode | Existing repository control | Enforcement / evidence |
|---|---|---|
| Artifact manifest accidentally includes itself | `tools/quality_artifact_manifest.py` rejects the output path as an input | `tests/quality_artifact_manifest_contract.py`; this package adds an explicit regression assertion |
| Artifact tampering, missing/extra files, duplicate names | Deterministic SHA-256 manifest generation and verification | `tests/quality_artifact_manifest_contract.py`; write-back workflow validates the exact allowlisted archive and hashes |
| Missing artifact allowlist entries | Explicit allowlist and equality/contract checks | Existing Quality artifact/write-back workflow and its contract tests; do not recreate PR #992 |
| Duplicate import identifiers / semantic observations | Importer verification and import-spec contract tests compare IDs, codes and semantic keys against master data | Existing configuration import-spec tests and importer checks |
| Cross-model/body-style contamination | State-transition overlap validation distinguishes Sandero hatchback from Stepway and requires explicit scope resolutions | `tools/project_state_transition.py`; PR #1047 regression/self-tests |
| Repeating completed source work | Canonical state stores reviewed reports/evidence paths and residual scope; source-selection transition rejects unregistered or overlapping work without resolution | `project/QUALITY_AND_SOURCE_VALIDATION_PROTOCOL.md`; `tools/project_state_transition.py` |
| Stale generated reports | Report registry, input fingerprints, report-impact and report-freshness checks | `tools/dkb.py report-impact`, `report-freshness`, Quality workflow and freshness guardrails |
| Stale PR head / stale base | Quality checks out the exact PR head and verifies the current base is an ancestor; merge procedure re-fetches head/base | `.github/workflows/quality.yml`; six required checks and merge contract |
| Stale project state / incomplete package receipt | Canonical state-transition gate validates package/report registry/history and source-selection evidence | `tools/project_state_transition.py`; repository-state and Quality checks |
| Workflow artifact write-back identity mismatch | Separate read-only runner and trusted-main write-back validate PR, main, run, artifact and SHA identity | `.github/workflows/verified-stepway-artifact-writeback.yml` and its dispatch contract test |
| Session resumes from an obsolete checkpoint | Fast-resume contract requires current GitHub SHA/PR/check reconciliation | `project/SESSION_CONTINUITY.md` and `project/SESSION_FAILURE_PREVENTION.md`; this package repairs the stale active checkpoint |

These mechanisms already cover substantial parts of the earlier recommendations. Do not create parallel ledgers, duplicate overlap detectors, or a second report registry.

## 3. Source Evidence Ledger — mandatory record shape

Every source fact that may become a master observation must be recoverable without relying on chat history. Reuse the repository's existing candidate-ledger and source-review artifacts where present. For each candidate retain, at minimum:

- stable candidate ID and disposition (`candidate`, `accepted`, `already_present`, `rejected`, `unresolved`);
- source ID, exact repository path and verified source SHA-256;
- market, model/model year, body style, grade, engine/fuel, transmission and other applicable configuration dimensions;
- printed page number and PDF physical page index as separate fields when they differ;
- exact section/table/cell and a short verbatim source excerpt sufficient to locate the value;
- normalized attribute/value/unit and a concise interpretation note;
- exact configuration IDs to which the evidence applies;
- prior master observation match or explicit reason no match exists;
- reviewer/date and any conflict, optional-equipment or cross-model boundary.

A source page being extracted is not equivalent to being semantically reviewed. A candidate with missing source text, uncertain applicability, or unresolved page numbering cannot pass the import gate. Keep accessory-only, optional-package and standard-equipment evidence distinct. Never transfer Stepway evidence to Sandero hatchback.

## 4. Import Integrity Gate

Before any import or master-data write:

1. Verify source registry identity, source SHA-256 and active source status.
2. Verify each source/configuration association and exact model/body/fuel/transmission/grade applicability.
3. Compare the candidate semantic key against all current master observations and all rows in the proposed package.
4. Reject duplicate IDs, duplicate codes and duplicate semantic keys; do not silently overwrite dated observations.
5. Require source excerpt, page/section, value, unit, date and interpretation for each accepted candidate.
6. Verify that every accepted candidate maps to exactly one intended import row and every import row maps back to one accepted candidate.
7. Reconcile imported row counts and IDs against the canonical master CSV after the importer runs.
8. Keep unresolved candidates outside master data and report them as unresolved, not as zero/false/unavailable.

Existing importers and tests enforce important portions of this gate. The source-excerpt-to-import-row bijection and a single cross-importer preflight remain an implementation gap; until a shared validator is added, package-specific importer checks and independent source review remain mandatory.

## 5. Artifact Integrity Gate

Before consuming or writing back an artifact:

- reject a manifest that includes itself, has duplicate names, missing entries, unexpected entries or invalid hashes;
- require exact archive-member/manifest equality and a strict path allowlist;
- reject symlinks, hard links, device entries, traversal paths and duplicate archive members;
- bind repository, workflow run, PR number, source branch, base SHA, head SHA and artifact ID in the metadata;
- verify the artifact bytes and all declared input fingerprints before any write;
- never execute PR-controlled code with write credentials.

The reusable manifest helper already rejects self-inclusion; the trusted write-back workflow already performs strict archive/identity checks. Any new artifact workflow must reuse those contracts rather than introducing a weaker custom path.

## 6. Workflow and file-mode contracts

- Keep PR validation on `pull_request`, read-only permissions and `persist-credentials: false`.
- A `workflow_dispatch` using `ref=main` executes the workflow definition on main; it does not execute a workflow definition that exists only on a PR branch. Validate this before designing a staged workflow.
- Keep read-only artifact production and trusted write-back as separate trust boundaries.
- No write-back is complete until canonical master files, source associations, state, report registry and generated documentation are all committed and validated.
- Git executable-bit changes are semantic repository changes. Review `100644`/`100755` transitions in every package diff; do not normalize modes as a side effect of content-only updates.
- The current project has targeted artifact and workflow contracts, but no repository-wide executable-mode allowlist gate has been verified. Treat unexpected mode drift as a release blocker; a dedicated mode-policy checker is still required before claiming automatic prevention.

## 7. No-Repeat Extraction Guard

Before extracting a page, table or candidate group:

1. Search canonical state, source audit, candidate ledgers, report registry, import specs, master rows and merged PR history for the same source SHA + printed page + configuration/attribute scope.
2. Reuse existing extracted text, page renders, candidate dispositions and source excerpts where available.
3. Reopen a completed candidate only when a new source revision, new configuration, changed master state, or documented evidence conflict makes it necessary.
4. Record the exact residual subset; never re-run a broad 77/65-candidate inventory to resolve a small number of remaining rows.
5. Preserve PDF physical page index separately from printed page number.
6. A workflow that produces a full-source extraction/render bundle must not run automatically on every main push. Trigger it only for an actual source-binary change or an intentional manual dispatch with a recorded, specific refresh reason. Changes to the analysis helper, receipt metadata or workflow definition belong in contract/quality tests and must not silently cause a full PDF re-analysis.

**Merged targeted safeguard (PR #1054, merge commit d9d0b1c190b57aa28ba7d5165f2cb5d6f015ce5a):** the Stepway brochure inventory workflow no longer runs automatically on every main push; its PR trigger is restricted to the archived PDF binary changing; manual re-analysis requires a reason of at least 20 characters, recorded in the output inventory manifest; and an explicit workflow-contract regression test enforces these trigger boundaries. This prevents the unconditional 21-page extraction/render job from repeating after unrelated merges.

**Merged cross-workflow source/page guard (PR #1055, merge commit 21b2f9702306f08936843207922082aade189e3d):** the reusable PDF analysis workflow calls `tools/pdf_extraction_reuse_guard.py` before extraction. It compares the requested source SHA-256 and physical page range with the existing canonical `official_dacia_pdf_candidate_ledger.json`, blocks overlapping pages with prior candidate extraction, and allows a repeat only when a specific refresh reason of at least 20 characters is supplied. Regression tests cover same-hash blocking, new revisions, uncovered pages, explicit refresh and the registered Stepway 1–21 page range. The six required PR checks and the focused workflow contract passed on the exact final PR head. This guard currently recognizes the five sources represented in the candidate ledger; it does not create a parallel ledger.

**Registered-source coverage audit (PR branch reliability/pdf-source-coverage-audit-20261213, validation pending):** a read-only audit and regression-tested coverage builder reconcile `data/master/sources.csv`, the canonical brochure candidate ledger, the native configurator page ledger, the Spring brochure source-to-master reconciliation and tracked PDF paths. The verified snapshot identifies 101 registered PDF sources (95 configuration PDFs and 6 brochures), 106 tracked PDF files, five candidate-ledger brochure sources / 114 pages / 4,256 candidates, and 70 configurator PDFs with 654 contiguous physical-page entries. All 70 configurator ledger documents match registered source codes and SHA-256 values exactly; every page has valid text/render hashes and successful rendering. The source ledger explicitly records that visual review was not manually classified, so this is a text/render inventory receipt, not semantic review. The sixth brochure, Spring, is separately covered by a 22-page rendered inventory and source-to-master reconciliation whose closure checks are complete. Twenty-five registered configuration PDFs have no standardized page receipt in these canonical page registries; this is not a finding that they were never processed. Existing source-specific documentary audits, reports and manifests must be reconciled before any repeat extraction. One active Duster MY26 2026-10-01 source lacks SHA-256, two Duster price-list records use remote URLs as their source paths, and seven tracked PDF paths have no direct source-registry path match.

**Remaining scope limits:** the 25-source gap consists of registered configuration PDFs outside the native configurator page ledger and brochure candidate ledger. Several already have source-specific documentary audit reports; the next reconciliation must map their existing page evidence to exact source SHA-256 and physical page numbers rather than reprocess them. Candidate review/disposition membership and durable run-manifest retention are not yet universally enforced. Do not describe the overall No-Repeat Extraction Guard as complete.

## 8. Data Throughput Monitor

Measure only durable changes between the verified base and final package head. Report at least:

- new canonical configuration-value observations;
- new canonical availability observations;
- new source/configuration links;
- new configurations, sources and attributes;
- updated/deleted master rows separately;
- new accepted evidence candidates and unresolved candidates separately;
- reports/docs/tests/code changes separately from master-data growth;
- time from first durable accepted evidence to canonical import.

The primary throughput KPI is **new verified master observations**, not the number of files, candidate rows, report entries, test cases or lines changed. Always report a 24-hour rolling count only from merged commits and compare the exact before/after master semantic keys. A report-only PR must explicitly show zero master-data additions.

A fully automated base/head throughput reporter is not present on the verified main branch at this checkpoint. Until implemented and covered by CI, compute the KPI from exact GitHub diffs and canonical CSV keys; do not estimate from chat or workflow log summaries.

## 9. State, CI and merge gates

- `project/state.json` remains canonical; checkpoint and generated summary must be reconciled against it.
- A package is not complete until its report registry, completion receipt, state and generated documentation agree.
- All six required checks must pass on the exact current PR head. The PR must be based on current main, zero commits behind, cleanly mergeable and non-draft before the standing auto-merge authorization applies.
- Any edit after checks invalidates exact-head evidence.
- Never alter branch protection or required check names to make a package pass.

## 10. Rollout status and next implementation order

**Implemented/enforced now:** manifest self-exclusion and SHA verification; artifact allowlists; exact PR-head/base checks; state/report consistency; duplicate import checks; cross-model scope resolution; report freshness; workflow identity checks; durable source-scope and session-continuity policy.

**Added by this package:** explicit manifest self-reference regression coverage; corrected active session checkpoint; a single reliability register documenting existing controls and precise remaining gaps.

**Merged in PR #1053 (merge commit cc270bc77420f7be5d550991dc795eb929814590):** a read-only validator for completed configuration-value evidence reports, enforcing the accepted-evidence/imported-row bijection and reusing the canonical importer for spec/master parity. It is regression-tested against the completed Sandero brochure receipt and tampering cases. This does not yet cover every historical report format or availability/range/price import family.

**Merged in PR #1054:** removal of the Stepway inventory workflow's unconditional main-push trigger, restriction of its PR trigger to the actual archived PDF binary, and a required recorded reason for manual full-source re-analysis.

**Merged in PR #1055:** source-SHA/physical-page overlap guard in the reusable PDF analysis workflow, reusing the existing official brochure candidate ledger. Scope is limited to five registered brochures/114 pages and pages with candidate records; it is not a universal all-PDF-family guard.

**Implemented on the current audit branch (pending CI and merge):** read-only registered-PDF coverage auditor, snapshot report and regression tests. This reconciles the 101 source-registry records against the five-source candidate ledger, 70-source configurator page inventory and 106 tracked PDF files. It does not re-extract any source and does not claim that unmatched sources are unprocessed.

**Still requiring dedicated implementation packages:**
1. extend source/page coverage to every registered PDF family and enforce candidate review/disposition membership, including durable provenance for completed extraction runs;
2. repository-wide executable file-mode allowlist/check;
3. automated base/head Data Throughput Monitor and rolling 24-hour merged-data KPI;
4. reusable workflow-dispatch/write-back orchestration only if the connected GitHub capability or approved Actions mechanism can safely trigger it.

Do not claim these remaining items are already automated. These repository-wide audits and monitoring enhancements are non-blocking backlog, not prerequisites for data completion or larger coherent import batches. Defer items 1–3 while the active current-source reconciliation has verified evidence and safe import specs; revisit only after the current data queue is materially closed or when a concrete defect demonstrates that one of these controls is needed. Do not reopen already completed residual observations.


**Merged in PR #1056 (merge commit `274d18acbb571b8f984e21123995fca9ef29c21a`):** read-only registered-PDF coverage audit, regression tests and Quality workflow integration. It reconciles 101 registered PDF sources/106 tracked PDFs with the canonical five-source brochure candidate ledger, 70-source/654-page native configurator page ledger, and separate 22-page Spring brochure source-to-master reconciliation. The 70 native configurator records match source-code/SHA-256 identities exactly and have contiguous physical-page entries with valid text/render hashes; their visual/semantic review is not claimed. Twenty-five configuration PDFs remain outside standardized page registries; they are not presumed unprocessed.

**Deferred, non-blocking infrastructure backlog:** the 25-source page-receipt reconciliation, the missing historical Duster SHA-256, two remote Duster `file_path` values and seven tracked PDF path aliases remain recorded for later cleanup. They do not block the active six-family current-cennik fact reconciliation or verified imports. If this backlog is resumed later, map existing evidence only; do not re-extract completed work or introduce a parallel evidence ledger.

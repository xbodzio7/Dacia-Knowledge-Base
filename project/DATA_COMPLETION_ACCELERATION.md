# Data Completion Acceleration Workflow

**Project:** Dacia Knowledge Base (DKB)  
**Status:** Active operating procedure  
**Scope:** Source-backed completion of missing vehicle data across models, configurations and model years.

## Purpose

Reduce repeated analysis, duplicate reports and avoidable CI cycles by using the repository's existing completeness and source-evidence artifacts as one coordinated work queue. This procedure does not authorize weaker evidence, speculative values or direct imports.

## 1. Reuse existing evidence layers; do not create a duplicate ledger

Use each existing artifact for its intended purpose:

1. `data/reporting/existing_configuration_missing_data_analysis.json` — portfolio-level prioritization of missing technical/equipment slots within its declared historical completeness scopes and `as_of` date. It is not a universal live inventory. Check its metadata sidecar, input fingerprints, report-registry status and scope cutoff before relying on it.
2. `data/reporting/official_dacia_pdf_candidate_ledger.json` — stable candidate identity, exact extracted text, source/page/line anchors and extraction status. A candidate is not a fact, configuration mapping or import instruction.
3. Source-specific disposition and entity-triage reports — decisions about candidate scope, duplicate review membership, explicit exclusions, entity-mapping leads and unresolved evidence. Check report-registry dependencies and freshness. A legacy report may be used as a navigation/history aid, not as fresh evidence until it receives complete provenance metadata and is refreshed.
4. Source-to-master reconciliation reports and proposed import specs — exact configuration/attribute mapping, current-master comparison and proposed changes. These remain separate from approved/applied master data.

Do not create a second cross-repository Gap Ledger while these layers can provide the same information. Add a new shared ledger only if a documented gap remains that cannot be represented by the existing report contracts; first define its owner, inputs, freshness dependencies, stable identifiers and tests.

## 2. Build the work queue from current evidence

Before selecting work, use this fast path:

- read `project/state.json` and follow its active package/next action;
- verify the current `main` SHA and check for an actually conflicting open PR;
- open only the exact retained source evidence, reconciliation/import spec and master tables needed for the selected residual batch;
- reuse prior verified source hashes, page evidence, dispositions and merged-import receipts without re-auditing their registries;
- compare exact natural keys against current master and exclude completed/imported facts;
- inspect broader source/report registries or refresh provenance only when the selected artifact is stale, its declared inputs changed, or a concrete integrity conflict requires it;
- do not let unrelated historical-source gaps, repository-wide coverage audits or infrastructure backlog block a current-source data batch.

For each candidate, compare the exact slot key against current master data: configuration, attribute, fuel type and gear number where applicable. Check scalar values, ranges and availability separately. An existing value from another source/date is not automatically equivalent to the target observation; retain provenance and validity context.

## 3. Use one disposition per candidate

Use the canonical dispositions required by `QUALITY_AND_SOURCE_VALIDATION_PROTOCOL.md`:

- `already_correct` — represented accurately; no-op, no duplicate row;
- `missing_importable` — exact source evidence and applicability support an import proposal;
- `requires_update` — a source-scoped correction is justified; preserve history;
- `explicitly_unavailable` — the source explicitly states unavailability for the exact scope;
- `source_conflict` — conflicting authoritative evidence; do not choose silently;
- `model_limitation` — the schema cannot preserve the meaning; defer and identify the required decision;
- `out_of_scope` — not part of this package;
- `Do sprawdzenia` — insufficient evidence; state the next verification action.

Every disposition must retain the candidate/source identifier, exact page/table/line or machine-readable location, source revision/hash, configuration applicability, printed value/unit, interpretation and current-master comparison. Candidate grouping or entity triage never authorizes import by itself.

## 4. Batch by logical closure, not by page or individual row

A package may combine multiple pages and attributes when they share all of the following:

- one source edition, market/model-year and validity scope;
- one model family and a coherent exact configuration set;
- compatible source-evidence and acceptance requirements;
- one reconciliation report and review boundary.

Prefer grouping one attribute across several exact configurations, or several closely related attributes for the same configuration set, rather than creating one package per row/page. Keep unrelated models, source editions, commercial/equipment domains or different validity periods separate. Preserve every configuration boundary and every source conflict.

Use the existing package/PR lifecycle: stabilize the logical package, perform focused checks, batch deterministic generated outputs, then run the full required quality matrix once on the final exact head. One logical closure package maps to one PR.

## 5. Refresh, validate and close the queue

After any master-data or declared report-input change:

1. regenerate affected analytical reports with their canonical generator, not manual edits;
2. freeze the complete dependency set before report generation: finish edits to source registries, triage/disposition inputs and their review-status metadata first; then generate the dependent report and provenance fingerprints;
3. regenerate provenance metadata and verify all declared input fingerprints. If a declared input changes afterward, preserve the original fingerprints and mark the dependent report `needs_review` until it is genuinely re-evaluated; never rewrite hashes merely to make the gate pass;
4. run report freshness and focused impact tests for changed report inputs;
5. recalculate dispositions only for the affected candidates;
6. inspect only generated artifacts and registry entries changed by this package; do not reopen unchanged reports;
7. independently compare this package's proposed/imported records to retained original source evidence;
8. run the full six required checks once on the final exact PR head.

A successful CI run proves technical contracts only. It does not replace visual review when PDF layout, symbols, footnotes or column alignment determine meaning.

## 6. Current Stepway application boundary

The 2026-12-06 residual disposition report covers 414 unique candidates: 180 descriptive non-import, 39 explicit non-import, 54 entity-mapping candidates and 141 candidates requiring reconciliation with existing evidence. The two Stepway residual reports are registered through a legacy compatibility path because they lack the required `report_metadata` block. Therefore their dispositions are useful for navigation and duplicate avoidance but must not be represented as freshly fingerprinted evidence until provenance-complete refresh.

**Project Owner override — 2026-12-08:** the earlier project-wide PDF/data-analysis restriction is rescinded. Resume source review and missing-data completion using existing page extracts, rendered pages, OCR outputs and source fingerprints before considering any new extraction; never repeat a page review whose current evidence already exists. The documented Stepway import runner may be used through its GitHub Actions workflow, but it is read-only and produces a review artifact rather than writing to the PR branch. Apply only the exact, source-verified records covered by the prepared import specifications and the normal review/CI gates. Candidate-specific exclusions remain in force: rear USB-C is still excluded pending component-scope resolution, and the internal Media Nav Live conflict must not be guessed away.

## 7. Efficiency and safety invariants

- Reuse stable candidate IDs and prior exact-scope reviews.
- Treat a verified no-op as completed work, not an import candidate.
- Never infer applicability, unavailability, price, surcharge or chronology from omission.
- Never collapse conflicting source observations or overwrite historical provenance.
- Do not use stale reports as live completeness evidence.
- Do not add a new framework when an existing report/generator can be extended safely.
- Do not weaken the six required checks, branch freshness, source-fidelity review or merge authorization to save time.

## Related documents

- `project/SOURCE_FIRST_EXTRACTION_WORKFLOW.md`
- `project/SOURCE_ASSIMILATION_STANDARD.md`
- `project/QUALITY_AND_SOURCE_VALIDATION_PROTOCOL.md`
- `project/ACCELERATED_MILESTONE_CLOSURE.md`
- `project/GENERATED_ARTIFACT_FRESHNESS_GUARDRAILS.md`
- `project/SESSION_CONTINUITY.md`


## 8. Single-pass report generation in Quality CI

The Quality workflow is also part of the data-completion acceleration path. On each Python matrix runner, generate the reviewed configuration-gap plan once before validation, writing its plan spec to the canonical reporting path and its JSON/Markdown diagnostic pair under that runner's `RUNNER_TEMP`. Generate the missing-data analysis once before tests. The later source-gap diagnostic step must copy those already-generated files into the upload directory; it must not rerun either generator. The configuration-gap evidence report remains a separate generator because it is not produced by the earlier steps.

When editing this workflow, preserve the distinction between mandatory validation and best-effort diagnostics: keep package preflight, report-impact, report-freshness, all tests and all six required check names unchanged. Diagnostic copy failures must be recorded individually and must not silently be represented as successful generation. Do not introduce path-conditional skipping of required tests or freshness checks as part of this optimization.

A contract test in `tests/test_package_workflow.py` guards the one-invocation rule and verifies that the diagnostic step reuses the generated files. Every new session must apply this rule before adding any further Quality workflow report generation.

## 8. Deterministic candidate-to-master matching and package prioritization

Use the existing evidence layers as a staged matching pipeline; do not build a parallel ledger or re-extract source text that is already fingerprinted and reusable.

1. **Resolve candidate identity first.** Find the candidate in `official_dacia_pdf_candidate_ledger.json` and reuse its stable candidate ID, source ID/revision, page/line anchor and extracted text. If the candidate already has a disposition or appears in a source-specific reconciliation report, reuse that decision and verify its freshness before re-review.
2. **Match against canonical master keys.** For scalar technical values, compare the exact tuple `(configuration_code, attribute_code, fuel_type_code, gear_number)`; for equipment availability use `(configuration_code, attribute_code)`; treat value ranges as a separate domain. Confirm that the proposed source is registered to the exact configuration and that observation/effective dates are in scope. A similar label, another configuration, another source edition or an older observation is not an automatic match.
3. **Assign exactly one disposition.** Use the canonical disposition vocabulary in Section 3. Record `already_correct` as a no-op; never create a second master row merely because another candidate or source edition repeats the same semantic fact. Preserve separate dated/source-backed observations only when the source and validity context justify them.
4. **Group by closure value, not candidate count.** Batch candidates sharing the same source edition, market/model-year, model family, exact configuration set and validity scope. Count distinct affected configurations and semantic slots after de-duplication; do not prioritize a batch by raw extracted text fragments or duplicate candidate rows.
5. **Prioritize with evidence and impact.** First select candidates with complete source identity/page anchors and a verified current-master comparison. Among equally evidenced candidates, prefer the coherent batch that closes the greatest number of distinct configuration/attribute gaps per source review. Keep unresolved conflicts, ambiguous applicability and missing provenance visible as blockers; do not promote them because they are easy to process.
6. **Reuse generated analysis.** Use the portfolio missing-data analysis only within its recorded historical `as_of` and configuration scope. Use source coverage/completeness outputs for their declared source/date scopes. After an import, regenerate only the affected live reports through their canonical generators and recalculate dispositions from the new master fingerprints.
7. **Freeze before expensive validation.** Finish source registry, disposition, import-spec and report-review-status edits before generating dependent reports. Run focused tests during development; run the full Quality matrix and all six required checks once the package is stable, then verify them on the final exact PR head.

The matching result is a proposal/disposition, not an import authorization. Import only after exact source evidence, configuration applicability, master-schema compatibility, duplicate checks and the package change-impact matrix all pass.


## 9. Mandatory no-repeat work selection and evidence reuse

Apply `project/SESSION_FAILURE_PREVENTION.md` Section 18 before every continuation and every data package. The no-repeat gate is mandatory.

- Check recent project conversation history for prior decisions, finished work, exact PR/run/artifact IDs and failed attempts; reconcile every relevant fact with live GitHub state.
- Build a reuse map from source hash/page through extraction/OCR/render, candidate disposition, import spec, current master rows, report fingerprints and CI. Existing valid outputs are reused, not recreated.
- A task already complete in the repository or a prior verified artifact is a no-op unless a defined freshness/integrity/regression reason requires narrowly scoped revalidation.
- Before using any prepared import spec, compare all IDs and natural keys against current canonical masters and the importer's current next-ID rule. A stale ID sequence is a spec defect, not permission to force IDs or restart extraction.
- Preserve exact failed-run logs and retry only the failing stage after repairing the cause. Never re-run source extraction, page review, unrelated generators or successful workflow jobs as collateral.
- Keep one durable checkpoint with exact evidence paths/hashes, source and report fingerprints, completed/no-op/excluded/blocked items, run/PR IDs and one next action. Update it with each material transition.
- Runner design preference: zero-input dispatch wherever a single eligible target can be derived safely from repository state. If explicit input is unavoidable, minimize it to one stable identifier and derive every other value. The assistant should dispatch and monitor workflows directly whenever the connected GitHub capability permits; ask the Project Owner to dispatch only when the capability/permissions are genuinely unavailable. Never ask the user to re-enter parameters already derivable from an open PR, canonical state or package selector.


## 9. Current-edition-first cennik completion (Project Owner priority, 2026-12-15)

The machine-readable temporal source selector is `data/source_intake/official_cennik_source_priority_20261215.json`. It defines exactly one current Polish MY26 cennik source per model family represented in the current portfolio. Read it before selecting any price-list task.

Operating rules:

1. **Current first:** reconcile the latest verified cennik for each model/year/market before any older source. The current set is Sandero/Sandero Stepway, Duster, Jogger, Bigster, Spring and Striker as listed in the manifest.
2. **Historical second:** earlier cenniks remain available for price timelines and change analysis, but are temporally marked `historical` in the manifest. An older missing hash, missing local archive or incomplete page receipt is not a blocker when a newer current edition is archived and hash-verified.
3. **Do not confuse lifecycle with time:** `data/master/sources.csv.status=active` means the source record is active in the registry. The validator permits only this lifecycle value for that column. Current/historical is a separate temporal role; never write `historical` into that status column.
4. **No duplicate price rows for unchanged amounts:** compare every printed price cell with current master data. If unchanged, reuse the price fact and record explicit confirmation by the latest source/date. Keep the current-source confirmation date separate from the original date on which the price changed; the UI must not present an old change date as proof that the value is stale.
5. **Use the printed date for each data section:** a newer cennik can explicitly date its technical table to an earlier date (for example Bigster November price list / October technical table). Reuse the exact prior technical observations when the newer source confirms unchanged content and applicability.
6. **Current source gaps only:** compare the complete latest cennik's prices, configuration matrix, equipment, options, packages, scalar technical values and ranges against exact master keys. Import only verified gaps. Historical-source-only candidates cannot outrank current-source gaps.
7. **No-repeat:** reuse existing hashes, text extracts, page renders, page reviews, import specs and dispositions. Reprocess only pages or facts with a documented source/content delta.
8. **Refresh stale conclusions:** a report is a dated assessment, not live truth. Refresh its conclusions against current main and all master changes after its base SHA before using it to declare a queue exhausted. Preserve old reports as historical evidence.
9. **One coherent package:** group the current six-model reconciliation into one logical current-source closure package; do not create one PR per model or a new duplicate gap ledger.

The 2026-12-10 cennik residual report is a useful prior baseline, but its conclusions must be refreshed against current main (including the 2026-12-12 Bigster Hybrid 155 voltage import). Its prior "no further safe import" conclusion must not be copied without this refresh.


## 9. Standing default: bulk-import-first execution

Effective 2026-12-18, the Project Owner has explicitly instructed that DKB data completion must operate in bulk by default, without repeated reminders.

### Required execution pattern

- Select the largest coherent source/model/configuration batch already supported by the current package and retained evidence.
- Reconcile all candidates in that batch against canonical master data, prior imports and source/configuration links before creating any rows.
- Group multiple attributes and configurations in one logical PR. Do not split work into one-attribute, one-page or one-row packages when the evidence and validity scope are shared.
- Import all missing_importable facts in the same package. A report-only result is exceptional and must explain, with counts, why no safe master-data rows were available.
- Preserve unresolved candidates as unresolved. unknown is a controlled data state, not a substitute for missing evidence or a negative fact.
- Reuse existing page renders, extraction, OCR, reports, receipts and prior dispositions. Process only changed or residual candidates.
- Batch deterministic dependent updates (import spec, importer, tests, completeness scopes, reports, registry, state and generated documentation) before opening one PR.
- Run focused checks while developing and the complete required six-check matrix once on the final PR head. Repair in-scope CI failures without asking the owner to relay technical details already available in GitHub.
- Merge automatically only after all six required checks pass on the exact final head, the branch is current with main, and GitHub reports clean mergeability.

### Mandatory throughput report

Every material work period must report:
- canonical master rows actually added in the period and rolling 24 hours;
- candidates reviewed and disposition counts;
- duplicates/no-op candidates avoided;
- unresolved or blocked candidates and the exact reason;
- PR/merge/check status.

Do not count reports, tests, documentation, source registrations or candidate dispositions as new master data. Do not present candidate totals as missing-data totals.

### No-reminder rule

The AI must apply this procedure automatically on every kontynuuj and every continuation of a data-completion task. It must not wait for the Project Owner to request bulk processing, import of already verified facts, duplicate detection, progress measurement or checkpoint updates.

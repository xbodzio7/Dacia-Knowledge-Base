# Accelerated Milestone Closure Mode

**Project:** Dacia Knowledge Base (DKB)  
**Status:** Active  
**Effective date:** 2026-08-01

## Purpose

This mode shortens the path from an already bounded backlog to a verified milestone or release without weakening evidence rules, final validation, or repository traceability.

It is used when the remaining work is known, logically related and small enough that repeated full-matrix runs and repeated Pull Request setup would add more overhead than safety.

## Activation

The mode is active when `project/state.json` contains:

```json
"execution_policy": {
  "mode": "accelerated_milestone_closure"
}
```

The canonical state may activate or deactivate the mode. Conversation history alone never activates it.

## Operating rules

1. Resolve the exact current package and remaining bounded backlog from repository state and generated analysis.
2. Combine multiple source reviews only when they form one logical closure package and preserve exact source, configuration, date, fuel, transmission and model-year boundaries.
3. Stabilize the branch before opening the Pull Request whenever repository tooling permits safe branch-only work.
4. During implementation run focused tests for the changed paths and contracts.
   - Before every commit/push, run the mandatory code preflight in `QUALITY_AND_SOURCE_VALIDATION_PROTOCOL.md`: inspect the full diff, compile changed Python files, verify imports/test discovery, run focused tests and relevant validators. Automated edits must be re-read and inspected before publication. A failed or unavailable preflight blocks publication as validated.
5. Batch mechanical repairs such as generated snapshots, counters and deterministic manifests before the final quality run.
   - Portfolio provenance tests must derive expected source counts, relationship counts, per-family source coverage and rendered hash counts from the canonical `sources.csv`, `configurations.csv`, `versions.csv` and `source_configurations.csv` inputs. Do not pin live derived totals to manually maintained constants. Keep fixed expectations only for deliberately historical snapshots; test live summaries against independently derived canonical relationships so legitimate source additions do not require editing test counters.
6. Run the complete required quality matrix once against the final Pull Request head SHA.
7. Merge only when the current head is green, mergeable and review-clean.
8. For a release, build twice from the exact release source commit, prove byte identity, verify the offline workspace and publish immutable assets.
9. Record the publication result and restore the next bounded package in canonical state.
10. Do not create temporary automation whose implementation and maintenance cost exceeds the remaining backlog.

## Non-negotiable boundaries

Acceleration never permits:

- skipping the final complete quality gate;
- publishing from an unverified or stale SHA;
- combining unrelated domains into one Pull Request;
- inferring missing source facts;
- transferring values between configurations, fuels, transmissions, grades, model years or sources;
- replacing missing evidence with `not_available`, zero or a guessed value;
- rewriting an existing public release;
- bypassing an `ACTION_REQUIRED` boundary.

## Pull Request rule

One logical package still maps to one Pull Request.

A closure package may contain several closely related sources or the release preparation and publication automation when they serve one explicit milestone and share one acceptance contract. Unrelated work remains separate.

## Validation cadence

All packages must also follow `project/QUALITY_AND_SOURCE_VALIDATION_PROTOCOL.md`. Acceleration changes the timing and batching of validation, never its evidence standard or acceptance criteria. Both technical-integrity and independent source-fidelity gates are mandatory for data packages.

During development:

- produce a source-to-master reconciliation inventory before import, with one disposition for every candidate fact;
- run focused unit and contract tests;
- regenerate only affected deterministic outputs;
- independently compare imported values and applicability mappings against the original source, not only importer output or tests;
- avoid repeated full-matrix runs after each mechanical correction.

At the final head:

- run all required Linux, Windows and supported-Python checks;
- run the complete repository quality gate on the exact final head SHA;
- confirm the independent source-fidelity review is complete and unresolved items are explicitly deferred;
- verify canonical project state;
- verify release assets when a release is in scope.

## Release cadence

An accelerated release may use one Pull Request plus a post-merge publication workflow when all of the following are true:

- the workflow targets the exact merge SHA;
- assets are built twice and compared byte for byte;
- the tag and release are absent before publication;
- public assets are verified after upload;
- the workflow records the publication and removes itself;
- a later commit cannot silently change the already published assets.

## Mandatory failure diagnosis

A failed test or CI job must be diagnosed before any test expectation, importer, data row or validator is changed. Identify the first causal failure, classify its root cause, inspect source and scope, make the smallest justified correction, run the focused reproducer, then rerun the final quality gate on the new exact head. Never treat a green result from an earlier SHA or a subset of jobs as validation of the current head. See `project/QUALITY_AND_SOURCE_VALIDATION_PROTOCOL.md` for the complete mandatory procedure.


## Gap-driven data completion and batching

Apply `project/DATA_COMPLETION_ACCELERATION.md` before selecting or batching source-to-master completion work.

The repository already has distinct, reusable evidence layers: the portfolio-level `existing_configuration_missing_data_analysis`, the generic official-PDF candidate ledger, source-specific candidate-disposition reports, and per-source reconciliation reports. These layers have different scopes and freshness requirements; do not create a parallel master gap ledger or treat a candidate disposition as an import decision.

For each logical package, reuse the existing candidate IDs and reports, verify their registered dependencies and freshness, compare only the in-scope configuration/attribute/fuel/gear slots with current master values, ranges and availability, and produce one explicit disposition per candidate. Batch by one source/model/validity scope and coherent acceptance contract, including an attribute across several exact configurations when appropriate. Keep unrelated sources and domains separate.

Refresh the portfolio missing-data report through its canonical generator after changes to its declared inputs. A historical `as_of` cutoff or legacy report registration must be visible and must not be presented as a live completeness result. Run focused validation during development and the full six-check matrix once on the final exact PR head. These efficiency rules do not relax source-fidelity review, provenance, import authorization, branch protection or merge approval.

## End of document

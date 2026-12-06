# Reporting workflow trigger-scope audit and reduction

**Date:** 2026-12-06  
**Scope:** 14 non-required reporting, comparison and data-product workflows  
**Status:** Implemented on a dedicated branch; pending GitHub Actions validation

## Objective

Reduce pull-request CI fan-out caused by documentation-only changes without weakening the six required branch-protection checks, removing manual dispatch, or skipping tests for relevant data/code changes.

## Workflows in scope

- Six model reporting workflows: Jogger Hybrid 155 automatic; Sandero Stepway Eco-G 120 automatic; Jogger Eco-G 120 automatic; Jogger TCe 110 manual; Jogger Eco-G 120 manual; Sandero Eco-G 120 manual.
- Six selection/comparison workflows: configuration selection export; comparison HTML; comparison bundle; comparison workbook; shortlist; shortlist HTML.
- Two data-product workflows: versioned release build/verification and verified public-release download/workspace verification.

## Dependency evidence

The workflows are not independent of their own YAML files or one model's specification alone.

- Model reports read shared master CSV data and model-specific completeness/evidence specifications under `data/reporting/` (including historical specifications).
- Shortlist and comparison generators read shared `data/master/` data, reporting specifications, and shared modules under `tools/reporting/`.
- Browser shortlist generation also reads the official model-media registry at `project/sources/dacia-pl-model-media-20260724.json`, local media/cache assets, and browser scripts/styles under `tools/reporting/`.
- Selection export consumes the generated browser shortlist, JavaScript selection logic, and the comparison-bundle generator.
- Release generation assembles the current shortlist, comparison bundle and cross-model view from shared data and tools; release/download tests exercise the offline workspace and its integrity contracts.
- The download workflow's consumer-guide tests read `project/guides/data-product-consumer-guide.md`, `README.md`, and the workflow definition itself.
- Regression tests import shared modules and inspect implementation files. Therefore the complete `tests/` and `tools/` trees are retained as trigger inputs.

## Implemented pull-request path scope

All 14 workflows now use the same conservative positive path set:

- `.github/workflows/**` and `.github/actions/**` — workflow and local action changes;
- `data/**` — master data, reporting specifications, source records and generated data inputs;
- `tools/**` and `tests/**` — implementation, shared dependencies and regression contracts;
- `project/sources/**` and `project/guides/**` — machine-readable source registries and user-facing product guides;
- `assets/**` — local media and other packaged assets;
- `README.md`, `CHANGELOG.md` — repository/product entry-point documentation;
- `requirements*.txt`, `pyproject.toml`, `setup.cfg`, `tox.ini` — Python environment and test configuration.

The manual `workflow_dispatch` trigger remains available in all 14 workflows. Changes limited to unrelated project narrative, package history, reviews, session notes, or canonical state documentation no longer trigger these 14 optional workflows. Those changes remain covered by the required Quality and Repository Baselines workflows.

## Required safeguards

- `.github/workflows/quality.yml` is unchanged and retains unfiltered `pull_request` execution for Python 3.10, 3.13 and 3.14 plus the Windows package job.
- `.github/workflows/repository-baselines.yml` is unchanged and retains unfiltered `pull_request` execution for generated documentation and canonical project-state checks.
- No branch-protection rule, required status context, merge policy, data file, or source record is changed.
- The existing `tests/data_product_consumer_guide_checks.py` workflow-contract test was extended (without adding a new test case) to verify that all 14 optional workflows retain the same declared input paths and manual dispatch, and that the two required workflow files remain unfiltered.
- The filters are deliberately conservative rather than model-specific: all data, tools and tests changes continue to trigger the optional workflows. Further narrowing requires a separately evidenced dependency graph and tests.

## GitHub path-filter limitation

GitHub evaluates at most the first 300 changed files for path-filtered workflow triggering. For an unusually large pull request where a relevant file may fall outside that evaluated set, the owner must manually dispatch the affected workflow(s) before treating the optional report validation as complete. GitHub also documents fallback behavior for very large commit ranges or diff timeouts. This limitation does not affect the six unfiltered required checks.

## Validation and release boundary

This branch is not yet validated. The complete pull-request CI result must be checked on the final exact head. The change is successful only if the six required checks pass and the 14 optional workflows run for this branch (because it changes their workflow definitions and adds a test). Do not merge automatically. A successful CI run is evidence for the trigger-scope change, not authorization to change branch protection or publish a data product.


## Validation-driven adjustment

The first CI attempt exposed an avoidable repository-state issue: adding a standalone test module increased the discovered test count from the canonical 2,056 to 2,058, which correctly caused the generated state/documentation baselines to fail. The standalone module was removed. Its assertions were folded into the existing consumer-guide workflow test method, preserving the existing test count while retaining the path-filter regression guard. No generated baseline or canonical state file was hand-edited.

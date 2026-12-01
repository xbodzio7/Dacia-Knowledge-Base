# Data Product Release Readiness Audit — 2026-12-01

## Status

- Latest public release: `data-products-v1.20.0`.
- Current source branch reviewed: `main`.
- Reviewed main SHA: `0bcacd734507de237d80d176982cedd9d11fde1c`.
- Candidate next version: `1.21.0` (not built or published).
- Release publication: blocked pending exact-SHA candidate verification and the Project Owner's manual workflow dispatch.
- This audit changes no master data, release assets, branch protection or release tags.

## Verified public baseline

GitHub's latest-release endpoint identifies `data-products-v1.20.0`, published 2026-10-27, at source commit `4c9bdfb66d071fdf25dc0a639ad89099b21bfa41`. Its release notes identify snapshot date 2026-10-01, 94 selected configurations, 26 independent scopes (25 comparable and one singleton), and the shortlist, full-portfolio comparison bundle and cross-model navigation view.

The README previously advertised v1.19.1. That was inaccurate and is corrected in this documentation package. The consumer guide already uses v1.20.0.

## Current release-builder scope on main

The current release builder does not simply copy the old v1.20.0 shortlist. Its `_write_shortlist` path calls the current shortlist collector and browser-catalog renderer, then requires the shortlist to contain every active configuration.

The release regression tests on the reviewed main revision expect:

- 105 active configurations in the complete shortlist;
- 27 reporting scopes in the full comparison bundle;
- 26 comparable scopes and one singleton;
- 200 within-scope comparison pairs in the cross-model view;
- no cross-scope pairs, rankings, recommendations or inferred values.

These are the current release-builder expectations and must be preserved unless master data and its declared scope change. The release builder also uses the current source-controlled interface modules, so the latest fuel filter and readable cargo-context improvements are eligible to appear in a new build. This is not a claim that a new archive has already been built or visually inspected.

## Historical portfolio products — important classification correction

The portfolio-family, family-comparison, model-version and source-coverage JSON products committed under `data/reporting/` explicitly carry `as_of: 2026-08-09`. Their summaries describe a bounded historical snapshot: 84 configurations, 22 versions, 23 reporting scopes, 105 provenance sources and 354 source-to-configuration relationships.

The existing test `test_committed_reporting_artifacts_remain_historical_snapshot` explicitly asserts the 2026-08-09 date and historical counts. The model-family tests also describe the comparison matrix as an intentionally frozen historical snapshot. These are not current-portfolio totals and must not be presented as if they were the 105-configuration / 27-scope release-builder view.

**Correction to the earlier release audit:** those historical counts are not, by themselves, evidence of broken current data or a reason to regenerate the artifacts. Do not remove the fixed historical contracts, rewrite the snapshots, or register them as current reports merely to make their totals match current master data. Preserve their historical scope and date. If these products are included in a future offline archive, the archive's navigation and release notes must identify them as historical snapshots and keep them distinct from current shortlist and comparison products.

The powertrain/transmission portfolio matrix also describes an 84-configuration / 22-version historical projection. Do not silently reinterpret it as the current 105-configuration catalogue.

## Release-readiness gates for v1.21.0

1. Re-read canonical `project/state.json` and the exact main SHA after every merge. The canonical data-work package remains the Stepway brochure reconciliation; this release audit is a separate delivery track and must not overwrite that package state.
2. Keep the current release-builder tests and source-backed interface improvements. Do not regenerate the intentionally historical 2026-08-09 portfolio snapshots as part of this release.
3. Review the final candidate inventory and every report/HTML entry point. Historical products must be visibly dated and must not be confused with current shortlist totals.
4. Build twice in independent empty output directories from the exact final publication SHA and compare the archive, manifest and checksums byte for byte. Verify the archive and extracted offline workspace after each build.
5. Verify the final candidate's source commit, selected-configuration count, reporting-scope counts, formats, asset inventory and SHA-256 values. The previous immutable release must remain unchanged.
6. Only after the exact-SHA evidence is complete, the Project Owner may manually dispatch `.github/workflows/data-product-release.yml` from `main` with version `1.21.0`. That workflow publishes on manual dispatch; do not use it as an exploratory dry run.
7. After publication, verify the public tag, release, exactly three canonical assets, manifest, checksums and public-download byte identity. Only then record the release as published.

## Tool and execution boundary

The GitHub connection can read and write repository files, create branches and PRs, and inspect Actions runs, jobs, logs and artifacts. It does not expose a workflow-dispatch action or a local Python runtime in this workflow. Therefore this session can prepare and validate source-controlled changes through PR CI, but it cannot honestly claim to have executed the release builder, produced two local candidates, inspected the complete ZIP bytes, or published v1.21.0.

A user-operated workflow dispatch is a final publication action, not permission to bypass the double-build and offline-workspace checks. If an independently permitted GitHub workflow is added to perform those checks before publication, it must keep publication in a separate, explicitly authorized stage.

## Evidence checked

- GitHub latest release: `data-products-v1.20.0`, published 2026-10-27, snapshot 2026-10-01.
- GitHub main ref: `0bcacd734507de237d80d176982cedd9d11fde1c`.
- Exact-main required checks: all six required checks succeeded on that SHA at audit time.
- Open PRs: none at audit time.
- Release workflow: `.github/workflows/data-product-release.yml`, with manual `workflow_dispatch` publication and a main-branch guard.
- Current release regression contract: `tests/test_data_product_release.py`.
- Historical snapshot contract: `tests/test_portfolio_model_family_summary.py`.


## Reproducible preflight implementation — 2026-12-02

PR #968 (https://github.com/xbodzio7/Dacia-Knowledge-Base/pull/968) was merged after all six required checks passed on its exact head `af6971a43825cc25c82263884f1b292307bf1c33`, all additional non-skipped checks passed, and the branch was confirmed current with `main` (`behind_by: 0`). Merge commit: `65471a2adc555e534fc5484d92d57a07ea417487`.

The release workflow now builds two independent candidates in empty output directories, verifies each candidate, compares the complete candidate directories byte-for-byte, materializes two offline workspaces from the verified assets, and runs the offline workspace verifier on both before uploading candidate A. The workflow contract test protects these gates. The PR workflow run completed successfully, including both workspace verifications and the byte-for-byte comparison. Its PR test version was `0.0.0`; this is evidence that the preflight workflow path works, not evidence that the actual `1.21.0` release candidate was built or published.

Publication remains deliberately separate: `workflow_dispatch` from `main` publishes immediately. The exact final-main candidate still needs to pass the double-build and offline-workspace gates in that manual run, followed by public tag/release/asset and download-byte verification. No release tag or public `v1.21.0` release was created by PR #968.

**Verified merge state:** `main` advanced to `65471a2adc555e534fc5484d92d57a07ea417487`. The six required checks on the resulting main commit were queued immediately after merge; their completion must be verified before treating the new main baseline as fully green. Branch protection and required checks were not modified.

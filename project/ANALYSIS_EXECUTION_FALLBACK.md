# Independent Analysis Execution and Recovery

**Status:** PR #963 (merge commit `4db46b5f11f09e96c58ad91a2accc427c5dda210`, 2026-11-30) and PR #966 (merge commit `0bcacd734507de237d80d176982cedd9d11fde1c`, 2026-12-01) are merged. The reusable GitHub Actions PDF workflow and versioned Colab fallback notebook are implemented, but neither route is operationally accepted until its prescribed runtime validation is completed. The separate Stepway import runner is plan-only after PR #1002; it has no automated write-back.  
**Applies to:** Source inspection, PDF extraction/rendering, report generation, deterministic comparisons and validation when ChatGPT's interactive data-analysis capability is unavailable.  
**Authority:** The repository and exact GitHub commit remain the source of truth. This document does not authorize changes to branch protection, required checks, merge policy or source-evidence standards.

## 1. Objective

DKB work must not depend on one ChatGPT session or one interactive analysis runtime. Analysis should be reproducible in a repository-controlled environment, with inputs, tool versions, exact commit, logs and outputs retained as GitHub Actions artifacts.

Use the strongest available path in this order:

1. **GitHub Actions** for repeatable repository-native operations.
2. **A separately prepared hosted notebook (Google Colab)** only for interactive analysis that cannot reasonably be expressed as a repository workflow. The notebook is a planned secondary adapter, not an available or connected DKB integration yet.
3. **Human-operated external review** of downloaded, provenance-labelled artifacts when neither ChatGPT nor a connected runtime can inspect them.

A restriction applies to the specific operation it governs, not automatically to the entire task. **Project Owner override — 2026-12-08:** the earlier project-specific restriction on PDF/ZIP analysis and Stepway import execution is explicitly rescinded. PDF/ZIP inspection, existing page-artifact review, OCR where needed, repository-controlled GitHub Actions analysis and the documented Stepway import workflow are now authorized. Reuse valid existing text/render/OCR artifacts and source fingerprints; do not re-extract or re-review pages whose evidence is already current. For new analysis, prefer the repository's pinned GitHub Actions workflows; continue to avoid local repository synchronization, terminal/Git Bash and unapproved external executors. This override does not weaken source-fidelity, provenance, report-freshness or CI requirements and does not remove candidate-specific exclusions or unresolved owner decisions (including the rear USB-C component-scope exclusion).

## 2. Existing GitHub Actions capabilities

The following capabilities were verified in the repository on 2026-11-30:

### 2.1 Quality workflow

File: `.github/workflows/quality.yml`

- Triggers on pull requests, pushes to `main`/development branches and manual `workflow_dispatch`.
- Uses Python 3.10, 3.13 and 3.14.
- The Python 3.14 job installs and verifies Poppler 24.02.0 (`pdftotext` and `pdfinfo`).
- Runs package preflight, report generation/checks, report-freshness checks and the test suite.
- Produces `dacia-knowledge-base-build` after the Python 3.14 job reaches its upload step, and `dkb-source-gap-diagnostics` through an `always()` upload step when the diagnostic directory exists.
- Both artifacts are configured for seven-day retention.
- Workflow permissions are read-only; generated outputs are run artifacts and are not committed back to the repository.

This is the primary current remote execution path for repository-native analysis and validation. A successful workflow proves only the commands and checks that actually ran on that exact SHA. It does not prove that every source page was visually reviewed or that every domain decision was made.

### 2.2 Stepway full-brochure inventory workflow

File: `.github/workflows/sandero-stepway-brochure-inventory.yml`

- Manually dispatchable; also runs for relevant source/workflow pull requests and pushes to `main`.
- Verifies the registered Stepway brochure through the source receipt and `tools/pdf_candidate_ledger.py`.
- Uses pinned Poppler 24.02.0, extracts layout-preserving text for all 21 pages and renders all 21 pages to PNG.
- Checks the extracted and rendered page counts, then uploads PDF metadata, page text, candidate ledger, page inventory and rendered pages.
- Artifact retention is 14 days.

This is the current full-brochure remote evidence path for the exact registered Stepway source. It creates a review bundle; it does not itself perform human visual review, resolve source conflicts or authorize imports.

### 2.3 Residual Review Bundle workflow

File: `.github/workflows/residual-review-bundle.yml`

- Manually dispatchable with an optional canonical `package_id`; an empty input resolves the default residual-review package from `project/state.json`.
- Runs the residual bundle contract tests, installs PDF tools, and invokes `tools/residual_review_bundle.py`.
- Uploads a source-verified bundle with 14-day retention.
- Uses read-only repository permissions and a pinned checkout action.

This workflow is intended for packages of kind `residual_review`; it is not a general-purpose arbitrary-PDF service.

### 2.4 Existing Jogger page-render workflow

File: `.github/workflows/jogger-historical-cennik-page-render.yml`

- Manually dispatchable.
- Verifies the archived Jogger MY26 2026-10-01 PDF by SHA-256 and page count.
- Renders only page 3 and uploads a PNG artifact.
- Artifact retention is 30 days.

This is a narrow, source-specific example, not a general PDF rendering service.

### 2.5 Baseline Repair

The Baseline Repair workflow is a separate trusted-main write-back mechanism for its explicitly allowlisted canonical generated documentation/state files. It is not a general report regeneration or source-data import mechanism. Follow its dedicated procedure in `project/BASELINE_REPAIR_WORKFLOW.md`; never grant PR code write credentials.

## 3. Manual fallback procedure in GitHub

When ChatGPT cannot run interactive analysis but GitHub Actions remains available:

1. Open the repository: https://github.com/xbodzio7/Dacia-Knowledge-Base
2. Select **Actions**.
3. Select **Quality** from the workflow list.
4. Choose **Run workflow**.
5. Select the trusted `main` branch for a repository-baseline run. Do not dispatch trusted-source analysis from an unreviewed PR branch.
6. Start the run and record its run URL, exact `head_sha`, event, workflow name and conclusion.
7. Open the run's **Artifacts** section and download the required artifact(s), retaining their original names.
8. Keep the downloaded outputs as diagnostic evidence until they have been reviewed. Do not copy them into `data/master`, overwrite tracked reports or commit them merely because the workflow succeeded.
9. For any proposed repository change, use a dedicated branch and PR. Require all six existing checks on the final exact PR head. Follow the current Project Owner standing authorization recorded in `project/AUTONOMOUS_MAINTAINER.md`: squash-merge automatically only after every exact-head, current-base and clean-mergeability gate is freshly verified; otherwise do not merge.

### What the current Quality artifact does and does not provide

- It provides generated build/diagnostic outputs listed in the workflow, plus logs and exact-run provenance.
- It does not write those outputs back to GitHub.
- A generated report in a temporary artifact is not automatically an approved tracked report.
- A passing `--check` is a freshness/contract result, not a substitute for source-page evidence review.
- A failing check must be diagnosed from the exact job log; do not weaken the check or hand-edit generated JSON/Markdown.

## 4. Exact-run evidence requirements

For every remote analysis run, record:

- repository and workflow filename;
- run ID and run URL;
- event type and selected branch/ref;
- exact commit SHA checked out by the workflow;
- source paths, source IDs, byte sizes and SHA-256 values where the workflow can calculate them;
- tool versions (at minimum Python and Poppler when used);
- command(s) and exit status;
- artifact names, IDs, expiration dates and manifest/checksum data where available;
- outputs reviewed, outputs not reviewed and unresolved limitations.

Never combine a passing result from one SHA with a later PR head. Any commit/head change requires fresh exact-head validation. Artifact availability does not prove that its contents have been inspected.

## 5. Google Colab as a secondary interactive adapter

Google Colab can provide a browser-based Python runtime without requiring a local repository checkout. A candidate versioned notebook now exists at `notebooks/dkb_pdf_analysis_fallback.ipynb` in PR #963. It has not yet been executed in Colab or accepted as an operational fallback. It downloads only public GitHub raw content at an exact commit SHA, verifies the expected SHA-256, extracts and renders a bounded page range, and packages the outputs with a manifest. It does not need a GitHub token or a local checkout.

The notebook must:

- accept an exact repository commit or a versioned source bundle and print the resolved SHA;
- use only read-only public repository access by default; never request or embed a personal access token;
- verify source paths, sizes and SHA-256 values before analysis;
- pin Python packages and PDF tooling versions;
- save outputs in a separate run directory, never overwrite canonical repository files by default;
- emit a machine-readable run manifest with inputs, versions, commands, outputs and limitations;
- distinguish extracted candidates from page-reviewed evidence and approved import decisions;
- never import into master data or push/merge changes automatically;
- export results for review and submit approved changes through the normal branch/PR/CI process.

Do not upload confidential credentials or private material to a third-party notebook. If a source is not public, obtain explicit approval for the chosen hosting and data-handling method before uploading it.

## 6. Reusable PDF evidence workflow — initial implementation (historical snapshot)

Candidate file: `.github/workflows/reusable-pdf-source-analysis.yml` (added to PR #963).

The workflow (merged in PR #963) is manually dispatched and accepts a repository-relative PDF path, the expected SHA-256 and a bounded 1-based page range. Its analysis job:

1. checks out the selected immutable commit without persisted credentials;
2. accepts only tracked PDFs under approved repository roots and rejects traversal, symbolic links, non-PDF signatures, files over 100 MiB and SHA-256 mismatches;
3. verifies Poppler `pdftotext` and `pdfinfo` version 24.02.0;
4. rejects invalid page ranges and ranges longer than 25 pages;
5. extracts layout-preserving text and renders the selected pages;
6. checks extracted/rendered page counts and writes a provenance manifest with source path/hash, commit, run, page range and tool versions;
7. uploads the review bundle with 14-day retention.

The workflow has read-only repository permissions, no write token, no repository mutation and no automatic import. Its pull-request trigger performs a safety-contract check; the actual PDF analysis runs only on `workflow_dispatch`. The initial rollout did not perform OCR. The separately versioned OCR extension and its current acceptance status are recorded in section 9 below.

**Acceptance status (updated 2026-12-07):** the reusable workflow and per-page OCR extension are present on the default branch following the merges of PRs #963, #964 and #966. The OCR implementation's workflow-contract validation passed, and all six required checks on PR #966's exact head `aa56cb2f0959fcaf3989f63d22e7082fddf6d3d4` passed. This validates the implementation and test gates, not real-PDF operational use. The real-PDF operational acceptance remains pending: manually dispatch the workflow against a known archived PDF using its independently verified SHA-256, then inspect the complete artifact before calling the fallback operational. Do not claim a dispatch or artifact inspection until GitHub provides evidence of the run and its outputs.

The workflow does not replace source-fidelity review, OCR where needed, the Stepway-specific candidate ledger, residual-review contracts, report freshness, package manifests or the independent data-quality gates. It must not weaken existing CI or branch protection.

The Colab notebook uses pinned `requests` and `PyMuPDF` versions, writes into a temporary runtime directory, creates a downloadable ZIP and never pushes results to GitHub. Its outputs follow the same core provenance contract (repository, exact commit, source path/hash, page range, tool versions, outputs and limitations). It remains a candidate until a real Colab execution is observed and its manifest/artifact reviewed.

## 7. Recovery decision table

| Available capability | Permitted work | Work that remains blocked |
|---|---|---|
| GitHub connector + Actions | Dispatch/read workflows through the GitHub UI, inspect logs/artifacts, review repository text and PRs | Any analysis not covered by an existing workflow |
| GitHub Actions only | Run repository-defined jobs and retain exact-run artifacts | Human semantic interpretation unless a reviewer can inspect outputs |
| Colab available and approved | Interactive Python/PDF/data analysis against a pinned snapshot | Automatic master-data import or merge |
| No analysis runtime | Documentation, planning, static repository review and CI evidence inspection | Byte comparisons, local regeneration, visual/source review not represented by existing artifacts |

## 8. Current known limitation and handoff

As of 2026-11-30:

- Quality workflow is an existing manual remote execution path.
- Dedicated PDF paths include the Jogger historical page-3 renderer and the Stepway full-brochure inventory workflow.
- The reusable read-only PDF analysis workflow was introduced by merged PR #963 and extended with per-page OCR by merged PR #966; it has not yet been accepted as operational because the required real-PDF dispatch and artifact review remain outstanding.
- A candidate DKB Colab notebook is included in PR #963, but it has not yet been executed in Colab or validated against a real archived PDF.
- Do not claim that a workflow was dispatched by ChatGPT unless a run ID and exact SHA are returned by GitHub.
- Keep data-analysis tasks blocked when no permitted runtime exists; continue independent GitHub/documentation work without fabricating results.

**Acceptance criterion for the fallback programme:** a future maintainer can select a documented workflow, reproduce the analysis from a pinned source snapshot, download a provenance-complete artifact and prepare a reviewed PR without relying on ChatGPT's interactive data-analysis feature or a local Git checkout.


## 9. Per-page OCR extension — 2026-12-01

The approved extension keeps the existing manually dispatched, read-only reusable workflow and its source-path, PDF-signature, SHA-256, page-count and 25-page-range validations. It does not replace the source-validation stage or modify repository data.

The implementation adds:

- the existing range-wide layout text output for compatibility, plus independent `pages/page-NNN-extracted.txt` files generated one PDF page at a time;
- one rendered `pages/page-NNN.png` image per requested page;
- independent `pages/page-NNN-ocr.txt` output using Tesseract `pol+eng`; extraction and OCR are never merged or substituted for one another;
- Tesseract 5.3.4 (`tesseract-ocr=5.3.4-1build5`) and language data packages `tesseract-ocr-eng=1:4.1.0-2` and `tesseract-ocr-pol=1:4.1.0-2`, with runtime version/language checks;
- a schema-version-2 `analysis-manifest.json` recording source/run provenance, selected page range, tool versions, OCR engine/languages, per-page file names, character counts, statuses, warnings and failures;
- page-separated full text logs in GitHub Actions. Untrusted extracted/OCR text is wrapped in GitHub Actions stop-commands markers so PDF content cannot inject workflow log commands;
- explicit empty-page, suspiciously short OCR, rendering failure, extraction failure and OCR failure records. Empty outputs are retained, never silently dropped;
- artifact upload with `always()` so page-level failure evidence is retained even when OCR or rendering fails.

The helper is `tools/dkb_pdf_source_analysis.py`; focused contract tests are in `tools/test_dkb_pdf_source_analysis.py`; they run in the workflow-contract job and in every Python version of the required Quality matrix. OCR is mechanical candidate text only. Tables, equipment symbols, footnotes, values and visual meaning still require human page review before any data import.

**Acceptance status (updated 2026-12-07):** the OCR extension was merged in PR #966. On its exact final head `aa56cb2f0959fcaf3989f63d22e7082fddf6d3d4`, all six required checks passed: Python 3.10, Python 3.13, Python 3.14, Package workflow / Windows, Generated documentation / documentation-baseline --check, and Repository state / project-state --check. The additional `workflow-contract` job also passed. This validates the implementation and test gates, not real-PDF OCR. Operational acceptance remains pending a manual dispatch against a known archived PDF and inspection of its complete artifact. Main branch protection and required checks remain unchanged. The Project Owner's standing automatic-merge authorization applies only when all six exact-head checks, current-base freshness and clean mergeability gates pass; see `project/AUTONOMOUS_MAINTAINER.md`.


### 2.6 Guarded Stepway brochure import runner

File: `.github/workflows/stepway-brochure-import-runner.yml`

This workflow is a source-specific, manually dispatched route for the two reviewed but unapplied Stepway brochure proposals:

- printed page 17: ten fuel-specific injection observations followed by five minimum-kerb-weight observations; the second specification is deliberately applied only after the first because its IDs depend on the first import;
- printed page 19: fifteen historical availability observations through the dedicated source-hash-checked importer.

Security and execution contract:

1. Dispatch only from the trusted `main` ref and provide an open same-repository PR number whose base SHA exactly equals current `main`.
2. The workflow has a single non-mutating `plan` path. It applies the proposals only inside a disposable copy of the exact PR head, verifies the archived source, importer results, canonical project-state/documentation generators, report-impact and report-freshness, then uploads a short-lived review artifact.
3. The job that checks out and executes PR-controlled code has read-only repository permissions; checkout credentials are not persisted. It does not receive write credentials or secrets.
4. The artifact and its checksum manifest are produced in the same execution domain as the PR-controlled code. The checksum proves transfer integrity only; it is not an independent authenticity or semantic-correctness check. Therefore the artifact is review-only and is never consumed by a privileged write-back job.
5. The workflow contains no `apply` input, write-enabled job, branch push, commit, or follow-up workflow dispatch. It cannot change a PR branch or master data. A successful plan is not an applied import and does not authorize one.
6. All six normal required checks remain mandatory for any separately prepared PR. This runner does not merge a PR, change branch protection, mark the package complete, resolve unrelated report findings or replace independent source-fidelity review.

Any future automated write-back requires a separately reviewed design in which trusted code from `main` independently validates the proposed semantic delta against the registered source hash, canonical schemas, exact candidate IDs, allowed keys/configurations, append-only/no-overwrite rules and generated-output contracts. It must treat the artifact as untrusted data, not trust a checksum generated by its producer, and must fail closed on every mismatch. Until that independent validation exists, retain plan-only behavior.

**Verified security state — 2026-12-07:** PR #985 was closed without merging. PR #1002 (`security: make Stepway import runner plan-only`) was squash-merged as `4cccf6d1facf2082f8d3d529e05081fcdda38952`. The current workflow has a single read-only preparation job and a review-only summary job; it has no `apply` input, write-enabled job, branch push, commit, or follow-up dispatch. Importer `--apply` commands run only inside a disposable staging copy to construct the proposed artifact. No staged result is written back to the PR or canonical master data. The artifact remains untrusted and must not be used as an independently authenticated source of truth.

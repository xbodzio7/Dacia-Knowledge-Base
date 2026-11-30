# Independent Analysis Execution and Recovery

**Status:** Operational fallback baseline; GitHub Actions path exists, general-purpose PDF handoff and Colab notebook are not yet implemented.  
**Applies to:** Source inspection, PDF extraction/rendering, report generation, deterministic comparisons and validation when ChatGPT's interactive data-analysis capability is unavailable.  
**Authority:** The repository and exact GitHub commit remain the source of truth. This document does not authorize changes to branch protection, required checks, merge policy or source-evidence standards.

## 1. Objective

DKB work must not depend on one ChatGPT session or one interactive analysis runtime. Analysis should be reproducible in a repository-controlled environment, with inputs, tool versions, exact commit, logs and outputs retained as GitHub Actions artifacts.

Use the strongest available path in this order:

1. **GitHub Actions** for repeatable repository-native operations.
2. **A separately prepared hosted notebook (Google Colab)** only for interactive analysis that cannot reasonably be expressed as a repository workflow. The notebook is a planned secondary adapter, not an available or connected DKB integration yet.
3. **Human-operated external review** of downloaded, provenance-labelled artifacts when neither ChatGPT nor a connected runtime can inspect them.

Do not use a different executor to evade an active platform restriction. A fallback is valid only when it is permitted by the active environment and its outputs can be verified.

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
9. For any proposed repository change, use a dedicated branch and PR. Require all six existing checks on the final exact PR head. Never merge automatically.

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

Google Colab can provide a browser-based Python runtime without requiring a local repository checkout. However, DKB does not currently have a reviewed, versioned Colab notebook or an authenticated Colab connector. Treat this as a future implementation, not as a currently operational fallback.

When a DKB notebook is introduced, it must:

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

## 6. Remaining gap: reusable PDF evidence workflow

DKB already has source-specific remote PDF workflows for the full Stepway brochure, residual-review packages and one historical Jogger price-list page. What is still missing is a reusable, read-only workflow for any approved repository PDF. The next engineering improvement should accept only a validated tracked source path and bounded page range, then:

1. verify the path is tracked and inside an approved source directory;
2. record SHA-256, byte size, PDF page count and Poppler version;
3. extract page text and render only the requested pages;
4. create an artifact manifest with source identity and page mapping;
5. upload text, rendered images and manifest as a short-lived artifact;
6. reject path traversal, untracked files, empty ranges and out-of-document pages;
7. never modify source files, master data, reports or project state.

This workflow must be implemented with focused tests and reviewed in a PR before it is treated as an operational fallback. It must not weaken existing CI or branch protection.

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
- The only verified dedicated PDF rendering workflow is the Jogger historical page-3 renderer.
- A Stepway-specific full-brochure inventory workflow is available; a reusable renderer for arbitrary approved repository PDFs is not yet available.
- A reviewed DKB Colab notebook is not yet available.
- Do not claim that a workflow was dispatched by ChatGPT unless a run ID and exact SHA are returned by GitHub.
- Keep data-analysis tasks blocked when no permitted runtime exists; continue independent GitHub/documentation work without fabricating results.

**Acceptance criterion for the fallback programme:** a future maintainer can select a documented workflow, reproduce the analysis from a pinned source snapshot, download a provenance-complete artifact and prepare a reviewed PR without relying on ChatGPT's interactive data-analysis feature or a local Git checkout.

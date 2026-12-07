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


## Real-PDF OCR artifact review — 2026-12-02

**Artifact:** `dkb-pdf-analysis-46768881727.zip`, workflow run [#46768881727](https://github.com/xbodzio7/Dacia-Knowledge-Base/actions/runs/46768881727). The ZIP passed archive integrity validation (68 entries, no corrupt member). Its manifest is schema version 2, method `per_page_text_extraction_plus_ocr`, event `workflow_dispatch`, run attempt 1. It identifies the source PDF as `PDF/Broszury/DACIA SANDERO STEPWAY broszura 20260202.pdf`, SHA-256 `800e6e6df78e55e9fd3ac270dd5df26447c82830c92ced112ee83c3b44595d48`, source commit `4a931bbef3189c370ddd830b5529c576eba07f7f`, pages 1–21. The PDF hash matches the canonical source fingerprint. Tesseract 5.3.4 ran with `pol+eng`; the required language data was available. All 21 pages have extraction, rendered PNG and OCR output files, and the manifest reports `page_count_complete: true`, with no failed operations.

**Technical execution result:** PASS for the 21-page extraction/render/OCR pipeline. Page 1 is explicitly recorded as OCR-empty; it is a cover page and the empty result is retained rather than silently omitted. Page 13 has a retained OCR stderr file containing `Detected 54 diacritics`, but its OCR operation is recorded as successful and there are no failed operations. The OCR stderr must remain available for diagnosis.

**Quality boundary:** successful execution is not equivalent to accurate transcription. Review of the extracted text, OCR text and rendered page images shows materially weaker OCR on dense or structured content:

- Pages 2–11, 16 and 21 generally track the native text extraction closely; still treat OCR as a candidate, not an authority.
- Page 12 (colour names and footnotes) has visibly incomplete OCR and should be read against the page image and native extraction.
- Pages 13–15 (equipment-version summaries) contain OCR omissions and character substitutions. The native extraction preserves substantially more text; page 13 also contains repeated U+0007 control characters in extracted text.
- Pages 17–20 (technical data, equipment matrices and dimensions) are especially unsuitable for OCR-only import. OCR text is much shorter than native extraction: page 17 2,469 vs 5,682 characters; page 18 3,257 vs 8,415; page 19 2,711 vs 5,052; page 20 399 vs 1,189. Table alignment, configuration columns, values and equipment markers can be lost or confused. The rendered pages and native extraction must be used together for any fact extraction.

The manifest emits `unexpected_control_characters` warnings on all 21 pages. Inspection of `tools/dkb_pdf_source_analysis.py` identifies a detector bug: the exclusion string is written as `"\\n\\r\\t\\f"`, so it contains literal backslash-letter pairs rather than actual newline, carriage-return, tab and form-feed characters. Consequently ordinary line breaks are counted as unexpected controls on every page. Pages 13–15 also contain genuine U+0007 controls (36, 20 and 23 occurrences respectively). The warning is therefore noisy but not wholly spurious. Correct the detector to compare against actual whitespace control characters, then separately report unexpected C0 code points and counts per page. Preserve raw extraction; do not silently strip controls.

**Operational disposition:** the OCR workflow is validated as an executable pipeline on the real PDF. Semantic/visual validation of OCR as a reliable standalone transcription is not passed. OCR remains a secondary search aid only; native PDF text extraction and rendered source pages remain the evidence basis. Do not import data directly from OCR text. For pages 12–20, use the page PNG plus native extraction, preserve unresolved ambiguities, and review table cells/footnotes visually before creating observations. This review does not itself reconcile pages 1–16 and 21 to master data or close the Stepway brochure package.

**Follow-up safeguard:** add a test/manifest rule that differentiates expected U+000C page delimiters from unexpected C0 control characters, retaining raw outputs and per-page counts. Treat low OCR-to-extraction character ratios as review signals, not pass/fail accuracy scores. The current run demonstrates that character volume alone cannot certify table transcription.


## Split candidate and publication workflow — 2026-12-07

The release lifecycle is separated into two explicit manual stages:

1. `.github/workflows/data-product-release.yml` is the candidate-only workflow. A pull-request run validates the workflow contract with the existing `0.0.0` test version. A manual run from `main` builds two independent candidates, verifies both, compares all candidate assets byte-for-byte, materializes and verifies both offline workspaces, and uploads only the verified candidate. The artifact retention is 30 days. This workflow has `contents: read` and must never create a tag or GitHub Release.
2. `.github/workflows/publish-approved-data-product.yml` is the separate publication workflow. It requires the exact version, source commit SHA, candidate workflow run ID and artifact ID. It refuses publication unless the candidate run is a successful `workflow_dispatch` of the candidate-only workflow from `main`, the artifact ID/name is present and unexpired in that run, and the supplied source SHA is still the current `main` SHA. It downloads the exact artifact ID, checks out the exact source SHA, verifies version, manifest and checksums, rejects an existing tag/release, and only then publishes the three canonical assets.
3. The Project Owner must inspect and accept the exact candidate before manually dispatching the publisher. A successful candidate build is not publication approval. No workflow in this lifecycle publishes as a side effect of candidate generation.

Both workflows use pinned action commit SHAs. The six required branch-protection checks and `main` protection are unchanged. A PR contract test protects the no-publish candidate boundary and exact-artifact publisher preconditions.

**Operational boundary:** this source change does not dispatch either workflow, build `1.21.0`, approve an artifact, or publish a release.


## Current release checkpoint — 2026-12-07 (supersedes earlier workflow instructions above)

This addendum is the current operational status. Where earlier sections describe the old single-stage publication workflow or say that the candidate has not yet been built, this dated checkpoint takes precedence.

### Current main and post-merge checks

- Current `main` SHA: `1603423a86f2e4168f1d2bca14a795bc4de63b9b` (merge commit for PR #1004).
- PR #1004 records three post-v1.21.0 follow-up scopes in `project/ROADMAP.md`: fuel-first engine filtering, a Striker model thumbnail, and canonical multilingual/cross-model parameter normalization including the Jogger completeness review. These are deferred until after v1.21.0; none is part of the current candidate.
- Post-merge `push` workflow runs on this SHA completed successfully:
  - `Repository Baselines` run 47782606985: success; includes `Generated documentation / documentation-baseline --check` and `Repository state / project-state --check`.
  - `Quality` run 47782606850: success; includes `Python 3.10`, `Python 3.13`, `Python 3.14` and `Package workflow / Windows`.
  - `Sandero Stepway brochure inventory` run 47782606779: success.
  - `Repository governance / main workflow integrity` also succeeded in the Repository Baselines run.
- These results do not alter branch protection or the six required checks.

### Exact v1.21.0 candidate evidence

- Candidate-only workflow run: [#47721423702](https://github.com/xbodzio7/Dacia-Knowledge-Base/actions/runs/47721423702).
- Source SHA: `86c8310aeb95da754b2a207e31b1ea2ce44f237e`.
- Version: `1.21.0`; snapshot date: `2026-11-02`.
- Candidate workflow conclusion: success. It completed 13 release contract tests, two independent builds, manifest/checksum verification, byte-for-byte comparison, and verification of two offline workspaces.
- Both workspaces reported: 105 selected configurations, 27 reporting scopes, 128 content files, 117 local index links and 3 canonical assets.
- Candidate artifact: `versioned-data-product-release-candidate`, artifact ID `16017239758`, size 15,097,828 bytes, SHA-256 `0678af46b9b74884c989067468736fad9dda66dfc122117fa4492f28decf88b0`.
- Artifact URL: https://github.com/xbodzio7/Dacia-Knowledge-Base/actions/runs/47721423702/artifacts/16017239758
- Artifact expiry: 2027-01-06.
- The artifact has not been downloaded or visually inspected in this workflow. No claim is made here about manual UI review or independent local inspection of ZIP bytes.

### Current publication procedure and approval boundary

- `.github/workflows/data-product-release.yml` is candidate-only and must not be used to publish.
- Publication is handled only by `.github/workflows/publish-approved-data-product.yml`, with exact version, source SHA, candidate run ID and artifact ID.
- Candidate success is not owner approval. Do not dispatch the publisher or create a tag/release without the Project Owner's separate explicit approval.
- Before any publication attempt, verify that the source SHA is still the current `main`, the candidate run remains successful and the exact artifact ID remains available and unexpired. If `main` has advanced, this candidate is no longer eligible; build a new candidate from the final source SHA.
- The connector used for this work does not expose a workflow-dispatch action. If publication is approved, the Project Owner must manually dispatch the publisher from `main` using version `1.21.0`, source SHA `86c8310aeb95da754b2a207e31b1ea2ce44f237e`, candidate run ID `47721423702` and artifact ID `16017239758`, but only after the eligibility checks above.
- The candidate remains unpublished. No tag or v1.21.0 GitHub Release has been created.

### Deferred scope and execution restrictions

- The three interface/data-quality items recorded by PR #1004 remain deferred until after v1.21.0. Do not rebuild or modify the current candidate to include them.
- No new master-data import, PDF reconciliation or analysis is authorized as part of this release checkpoint.
- Do not inspect the candidate artifact through an alternate local/runtime execution path while the PDF/data-analysis restriction remains active.
- A post-merge brochure-inventory workflow also ran automatically on the merge push. Its successful workflow status is recorded above; its generated outputs have not been reviewed or used for data changes in this release track.
- The next release-track action is the Project Owner's practical review of the exact candidate (shortlist, filters, comparisons, XLSX, navigation and offline behavior). Publication remains a separate approval decision.


## Publication completed — 2026-12-07 (supersedes the unpublished candidate status above)

The v1.21.0 candidate was subsequently approved by the Project Owner and published successfully through the separate publisher workflow.

### Exact publication evidence

- Publisher workflow run: [#47792245797](https://github.com/xbodzio7/Dacia-Knowledge-Base/actions/runs/47792245797) — completed successfully.
- Publisher job: `publish-approved-candidate` — success; all publication steps completed.
- Candidate workflow run: [#47790099390](https://github.com/xbodzio7/Dacia-Knowledge-Base/actions/runs/47790099390) — successful candidate-only build.
- Candidate source SHA and release target: `1603423a86f2e4168f1d2bca14a795bc4de63b9b`, equal to the current `main` SHA at publication and still equal to `main` at this checkpoint.
- Candidate artifact ID: `16046391371`; name: `versioned-data-product-release-candidate`.
- The publisher downloaded that exact artifact ID. GitHub Actions reported the downloaded artifact SHA-256 as `5c9637bc044768480602ff72ac2fedb80c9d0ab2efd5cc6456c74d309dce1c4b`, matching the candidate artifact digest.
- The publisher verified version `1.21.0`, source SHA, manifest and checksums before publication.

### Public release and canonical assets

- Release: [Dacia Knowledge Base Data Products v1.21.0](https://github.com/xbodzio7/Dacia-Knowledge-Base/releases/tag/data-products-v1.21.0).
- Tag: `data-products-v1.21.0`, pointing to `1603423a86f2e4168f1d2bca14a795bc4de63b9b`.
- GitHub Release ID: `472071681`; published at `2026-12-07T09:40:09Z`.
- ZIP: `dacia-knowledge-base-data-products-v1.21.0.zip`, 97,090,835 bytes; GitHub asset digest `sha256:34a680585c4c9b8fe41618427a74070892587a82728490f10afd01ce6a50ea6d`.
- Manifest: `data-product-release-manifest.json`, 32,519 bytes; digest `sha256:bb07ccb0179c1034de0dbbafea9023401f644a6df34ebd088d62e3c83869e43d`.
- Checksums: `SHA256SUMS`, 214 bytes; digest `sha256:d2370a94ec5ae06b541a253b1e0128a20f8e9cab1068e748e1a66b62d7ca1765`.
- The release contains exactly the three canonical assets. The release API confirms that all three assets were uploaded. The archive was not independently downloaded or inspected in this ChatGPT session; its build-time verification and the publisher's exact-artifact, digest, manifest and checksum checks are the evidence recorded here.

### Disposition

- v1.21.0 is **published**; it is no longer an unpublished candidate.
- The candidate-only / separately approved publisher boundary worked as designed. The publisher was manually dispatched once with the four exact identifiers and completed without failure.
- The three follow-up items remain deferred: fuel-first engine filtering, Striker thumbnail, and canonical multilingual/cross-model parameter normalization including Jogger completeness review.
- The Stepway PDF/data-analysis restriction remains active. Publication does not authorize PDF inspection, source reconciliation or new master-data imports.
- PR #1005 was explicitly authorized and squash-merged on 2026-12-07; merge commit: `ca20fff2c555d029f15b9e1c69752678dc586fac`. Its six required checks passed on its exact final head before merge.


## One-input publisher implementation — 2026-12-07 (candidate PR; supersedes the four-input procedure above)

The publisher is being simplified so its only manual input is the exact semantic version. The Project Owner still initiates the publisher manually from `main`; candidate generation remains a separate manual action and does not publish.

The implementation in this PR:

- checks out the exact publisher workflow commit and confirms that it is the current `main` SHA;
- searches all candidate-only workflow-dispatch runs for that exact SHA and accepts only completed successful runs from branch `main` using `.github/workflows/data-product-release.yml`;
- inspects the canonical candidate artifact in each eligible run, requiring its exact name, a unique unexpired artifact ID and GitHub's SHA-256 digest;
- downloads each exact artifact ID through the GitHub Actions artifact API, recomputes the ZIP SHA-256, safely validates ZIP member paths, and reads the embedded release manifest;
- selects only candidates whose manifest version equals the requested version and whose `repository_commit` equals the exact current `main` SHA;
- if multiple candidate runs match the same version and source SHA, requires identical artifact digests; conflicting candidates cause a hard failure rather than an arbitrary choice;
- runs the existing canonical release verifier against the selected candidate, including its manifest and checksum validation;
- checks that `main` has not advanced again immediately before publication, refuses an existing tag/release, and publishes only the three canonical assets.

The helper has focused unit contracts for exact run filtering, artifact uniqueness/expiry, ZIP path safety, downloaded-artifact digest verification, manifest identity, version-matched selection and ambiguity refusal. The workflow retains `actions: read` and `contents: write` only in the publisher job; candidate generation remains read-only. The six required `main` checks and branch protection are not changed.

**Validation status:** implementation is on branch `release/one-input-publisher`; final correctness is pending the six required checks on the final PR head. No workflow was dispatched, no candidate was downloaded outside GitHub Actions, and no release/tag was created by this change. The existing published v1.21.0 release remains unchanged.

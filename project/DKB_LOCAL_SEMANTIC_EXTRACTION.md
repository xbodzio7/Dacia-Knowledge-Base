# DKB local semantic extraction with Ollama

**Status:** local candidate adapter and bounded batch orchestrator implemented; still not connected to a trusted AE importer/write-back executor.

## Purpose

Use the Project Owner's local Ollama installation as a no-cost semantic analysis component for text that has already been extracted from registered Dacia PDFs. The adapter does not download PDFs, extract pages, render images, select canonical configurations or attributes, create import specifications, or modify master data.

The first supported model is qwen2.5:7b-instruct. The local API is accessed through Python's standard library; no Python package, cloud endpoint, API key, or paid service is required.

## Data flow

1. Reuse an existing page-text artifact or candidate-ledger page text. Do not rerun PDF extraction or rendering merely to feed the model.
2. Call tools/dkb_ollama_semantic_extractor.py for one source page at a time.
3. The model proposes documentary candidates with a descriptive label, a verbatim value, an exact source quote, and a broad candidate kind.
4. The adapter rejects any quote that is not an exact substring of the supplied page text, any value not copied verbatim from its quote, duplicate candidates, unknown response fields, malformed JSON, and invalid source identity metadata.
5. The adapter writes a new candidate-only JSON file. Existing output files are never overwritten.
6. A later trusted AE stage must independently reconcile source code/SHA/page identity, canonical configuration and attribute mappings, natural keys, existing master observations, and importer contracts. Human/semantic review remains required where evidence does not uniquely establish the mapping.

## Local privacy and execution boundary

- The endpoint is restricted to plain HTTP loopback addresses on port 11434. Remote hosts and alternate ports are rejected so documentary text is not silently sent to a cloud service.
- Requests use JSON mode, stream=false, and temperature=0.
- The model response is untrusted. Only the exact quote/value checks are treated as deterministic evidence checks.
- Candidate labels and candidate kinds are suggestions, not canonical DKB codes or approved classifications.
- The output explicitly records that canonical mapping was not performed and master data was not mutated.
- No GitHub Actions workflow calls the user's local Ollama endpoint. Hosted GitHub runners cannot reach a workstation's loopback interface.
- Do not install a self-hosted GitHub runner or expose Ollama to the network as part of this initial slice. A later local-runner design requires a separate threat-model and owner-approved setup.

## Command

Run from the repository root after confirming that the selected text file is an already-existing extracted page artifact:

    python tools/dkb_ollama_semantic_extractor.py --text-file PATH_TO_EXISTING_PAGE_TEXT --source-code SOURCE_CODE --source-sha256 SOURCE_PDF_SHA256 --page PAGE_NUMBER --output PATH_TO_NEW_CANDIDATE_JSON

The default endpoint is http://127.0.0.1:11434 and the default model is qwen2.5:7b-instruct. Optional flags are --model, --base-url and --timeout. The output path must not already exist.

## Current limitations

- The current DKB candidate ledger stores line-level candidates, not necessarily a ready-made whole-page text file. The adapter deliberately accepts an explicit page-text file rather than inventing a conversion path or repeating extraction.
- The single-page CLI accepts caller-supplied source metadata. The batch runner instead validates bundle source code, PDF SHA-256, path, date and market against the canonical current Polish MY26 cennik registry fetched from a fixed public DKB URL.
- Exact quote validation proves textual provenance, not semantic correctness, configuration applicability, or canonical data-model mapping.
- Neither local component is yet invoked by the GitHub-hosted AE workflow. The batch runner is a local helper, not a trusted importer or production AE execution path.

## Validation

The automated tests use a mocked HTTP response. They do not require Ollama to be running and do not make network calls. Live model quality and throughput remain a separate local acceptance test.


## Bounded local batch runner — 2026-12-21

Added `tools/dkb_ollama_batch_runner.py` to orchestrate the single-page adapter over an existing page-text input bundle.

- The runner fetches the canonical current-cennik registry from one fixed DKB raw-content URL; it does not accept a user-supplied registry URL.
- It accepts only a `dkb_existing_page_text_input_bundle` marked `extraction_reused=true` and `pdf_reextracted=false`.
- It requires the bundle's source code, source PDF SHA-256, repository path, document date and market to match exactly one current MY26 Polish source in that registry. Historical sources are rejected.
- The page selection is mandatory and explicit (`--pages 1,3`); there is no all-pages default. Empty selected pages are skipped.
- Existing candidate output is reused only when source identity, page number and exact input-text SHA-256 match. A conflicting output is rejected and never overwritten.
- New results remain candidate-only. The runner does not create canonical import specs, choose configurations/attributes, invoke trusted importers, or mutate master data.
- The runner records origin artifact metadata when supplied, but this is not a substitute for AE independently verifying the page-text artifact provenance. Quotes are proven only against the supplied text file at this stage.
- Regression tests cover canonical-source matching, historical-source rejection, explicit page selection, empty-page skipping, idempotent reuse and conflict/no-overwrite behavior.

Example (run from repository root after extracting the already-prepared input bundle):

```powershell
python tools/dkb_ollama_batch_runner.py --manifest .\manifest.json --page-text-dir .\page-text --output-dir .\candidates --pages 1,3
```

This example is intentionally limited to explicitly selected pages; it is not an instruction to process every Striker page. The current Striker reconciliation already represents most of its cennik facts, so no page should be sent to Qwen merely because it exists.

**Remaining integration gap:** connect these candidate artifacts to a local AE validation command that verifies the retained page artifact identity/hash, checks existing observations and canonical importer contracts, and produces only a reviewed package-scoped import plan. The protected staging/apply/PR write-back path remains a separate gate.


## Review-only candidate-to-canonical triage — 2026-12-21

Added `tools/dkb_ollama_candidate_canonical_triage.py` as the first deterministic bridge from local candidate JSON to DKB master registries.

- Revalidates candidate source identity, page number, exact retained page-text SHA-256, exact quote/value inclusion, and the declared input-bundle artifact ID/digest.
- Independently matches source code, PDF SHA-256, repository path, document date and market against `data/master/sources.csv`.
- Resolves attributes only by exact active attribute code or exact active attribute name; no fuzzy/semantic mapping.
- Resolves configuration only when the source has exactly one active `documents` relationship. Multi-configuration sources remain unresolved rather than inheriting applicability.
- Detects already-present values and source-scoped value conflicts.
- Emits a review-only JSON report. Every newly mapped candidate remains `mapped_needs_human_review`; importable count is always zero. It does not create import specs or mutate master data.

Important boundary: without a canonical verified receipt, artifact ID/digest remain declared metadata and the report says `declared_only_not_independently_verified`. With `--provenance-receipt`, the tool validates the committed receipt and exact selected page-text hash, then reports `github_api_archive_digest_and_page_text_verified`. Both modes remain review-only and non-importable; human evidence review and the existing AE importer gates are still required.

Example with the verified Striker receipt:

```powershell
python tools/dkb_ollama_candidate_canonical_triage.py --candidate .\\candidates\\page-03.candidates.json --manifest .\\manifest.json --page-text .\\page-text\\page-03.txt --master-dir .\\data\\master --provenance-receipt .\\data\\source_intake\\verified_input_bundle_receipts\\striker_my26_20261102_artifact_14963738199.json --output .\\review\\page-03-triage.json
```

## Protected AE output-artifact digest verification — 2026-12-21

The protected approved-import write-back workflow is being hardened to compare the downloaded ZIP archive against the SHA-256 digest returned by GitHub's artifact API for the exact artifact ID associated with the successful apply run. The workflow fails closed if the API digest is absent or malformed, or if the downloaded archive hash differs; archive extraction and CSV/provenance validation happen only after this comparison.

This protects the immutable **apply-result** artifact used by the protected write-back stage. It does not yet independently verify the **input page-text bundle** consumed by local Ollama. The local candidate-to-canonical triage remains review-only and explicitly reports input-bundle artifact provenance as declared-only. A separate trusted-main verification stage for the input bundle is still required before candidate output can become an approved import plan. No PDF re-extraction, master-data mutation, or import is authorized by this change.

## Trusted original input-artifact verification — 2026-12-21

Added `.github/workflows/verify-ollama-input-bundle.yml`, a read-only trusted-main verifier for an existing GitHub Actions source-text artifact. It is designed to run automatically after the workflow is merged to `main`; it also exposes explicit `workflow_dispatch` inputs for later artifacts.

The first verification target is the already retained Striker MY26 source-text audit: run `45487054378`, artifact `14963738199`, name `striker-my26-20261102-source-text-audit`, GitHub API digest `sha256:058dd3f3708ab4f887d4f0d0997837dae3952fbc6e093db147482fb448b09a5c`, source `src_pl_striker_price_my26_20261102`, eight pages. The artifact is retained until 2026-12-24; it is reused, not regenerated.

The verifier checks that the origin run completed successfully on this repository's `main`, the artifact belongs to that exact run, its immutable GitHub API digest is well-formed, and its downloaded ZIP SHA-256 matches **before extraction**. It then rejects unsafe/duplicate archive paths and symlinks, checks the embedded capture manifest and source identity, confirms all eight retained page-text files, and hashes each page. It has only `actions: read` and `contents: read`; it cannot write to the repository or master data.

The first trusted-main verification completed successfully in run `50794316769` on main SHA `35355522a05b9d00aa4317eb2101c553d6db078a`. The downloaded ZIP matched the GitHub API digest before extraction; the exact run/artifact linkage, capture manifest, source identity, safe archive paths and all eight page-text file hashes passed. The generated receipt SHA-256 is `da4a63f7c6a7d309bb78fc828825df508c3132d401bc065e9434a473d639cdc6`.

This change commits that exact receipt at `data/source_intake/verified_input_bundle_receipts/striker_my26_20261102_artifact_14963738199.json` and extends `tools/dkb_ollama_candidate_canonical_triage.py` with optional `--provenance-receipt`. When supplied from the canonical repository receipt directory, triage verifies the receipt's own canonical SHA-256, repository/source/artifact identity, GitHub archive digest, selected page-text hash and byte size. Without the receipt, provenance remains `declared_only_not_independently_verified`; with a valid receipt it is marked verified. Either way the output remains review-only, `importable_count=0`, and no importer spec or master write is possible.

Page 7's retained text file is one byte (newline only); its diagram remains visual evidence and is not converted into invented text. The existing rendered page is reused. No PDF extraction/rendering, import or master-data mutation is performed.

## AE import-manifest provenance gate for Ollama candidates — 2026-12-21

The shared validator `tools/dkb_ae_artifact_provenance.py` now centralizes canonical receipt integrity, repository/path, source/artifact identity and page-text hash checks. Local candidate triage and the AE import-manifest validator use the same receipt contract.

For an import package whose package-local evidence receipt declares `candidate_origin: ollama_semantic_extraction`, the manifest builder now requires:

- `artifact_provenance_receipt`: repository-relative path under `data/source_intake/verified_input_bundle_receipts/`;
- `provenance_receipt_sha256`: the exact canonical receipt hash;
- exact `source_path`, `document_date`, `market`, `page_count`, `origin_artifact_id` and plain-hex `origin_artifact_sha256`;
- for every reviewed page, `page_text_sha256` and `page_text_size_bytes` matching the trusted receipt.

The builder copies the validated provenance reference into the generated manifest. `validate_manifest` independently rechecks it, and the existing AE executor invokes that validator in both plan and approved-apply modes. Missing, mismatched or tampered provenance therefore blocks the manifest before any importer can run. Existing non-Ollama/manual evidence packages keep their prior schema and behavior.

This is a provenance gate, not an evidence-approval shortcut: candidate values still require human review, exact quote validation and the existing package/import approval. No importer spec is generated automatically from model output; no model writes to master CSVs; all candidates remain non-importable until a separately reviewed package is built.

# DKB local semantic extraction with Ollama

**Status:** first local adapter implementation; candidate-only and not yet connected to a trusted AE executor.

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
- The caller supplies source code and source PDF SHA-256. A future AE integration must resolve these values from the canonical source registry rather than trusting arbitrary package or model output.
- Exact quote validation proves textual provenance, not semantic correctness, configuration applicability, or canonical data-model mapping.
- The adapter is not yet invoked by the GitHub-hosted AE workflow. The next increment should add a local, explicitly invoked AE command that consumes existing retained page text and emits candidate artifacts, then test the full handoff without any master-data write.

## Validation

The automated tests use a mocked HTTP response. They do not require Ollama to be running and do not make network calls. Live model quality and throughput remain a separate local acceptance test.

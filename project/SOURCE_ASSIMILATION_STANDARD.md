# Complete Source Assimilation Standard

**Project:** Dacia Knowledge Base (DKB)  
**Status:** Active  
**Effective from:** 2026-08-02

## Purpose

This document defines the mandatory treatment of every documentary source used by DKB. It prevents partial, question-driven reading from being mistaken for complete source analysis.

## Core rule

Every PDF, brochure, price list, saved configuration, instruction or equivalent documentary source must be analysed from the first page to the last page before it is considered assimilated.

Reading only the pages needed for the current package is allowed for preliminary triage, but it must be labelled `partial_review` and must not be described as complete source analysis.

## Source selection by information type and temporal target

There is no single rigid ranking that applies to every vehicle fact. Select the source that is best suited to the **kind of information**, the **exact configuration**, and the **time period being described**. Reuse verified evidence already retained in the repository; do not repeat completed extraction merely to restate a known fact.

### Current configuration state and equipment

For current Polish-market configuration state, standard/optional/package availability, option dependencies and configuration-specific equipment facts that are absent from the already-reviewed applicable cennik, prefer the **current official Dacia Poland configurator (including the R-PLUG configurator where applicable)**, provided the exact model, grade, engine/fuel, transmission, seat count and other relevant selectors can be verified. Record the observation date, exact selected configuration, visible section and the exact displayed evidence. A live configurator observation describes the captured current state; it must not silently overwrite an older dated fact.

### Technical specifications

For technical specifications, prefer the official brochure, technical sheet, homologation or other official technical documentation when it provides a clearer, more precise and appropriately dated value with explicit applicability. Use the current configurator when the technical value is genuinely absent from those documents or when it is the best available source for an exact current configuration. Preserve units, measurement basis, date and configuration scope.

### Prices, versions and cennik facts

The applicable official Polish cennik is the authoritative source for prices, commercial versions/grades, option prices and any equipment or technical facts that it explicitly states for the relevant market and validity period. For historical product states, the dated cennik remains the baseline for facts whose validity it establishes. Where the relevant cennik has already been checked and contains no value for a gap, do not repeat its extraction; proceed to the source best suited to that missing fact.

### Reconciliation and other sources

Other official dated documents and manufacturer sources may complete or clarify a fact when their scope is explicit. Resolve apparent conflicts by considering temporal relevance, exact configuration applicability, source precision and the meaning of the field—not by applying a mechanical source ranking. Retain material conflicting observations and their provenance; do not silently discard or overwrite them. Use non-official sources only when explicitly permitted and clearly distinguished from official evidence.

The following rules apply to every source class:

- Match every observation to the exact model, market, version, engine/fuel, transmission, seat count and other applicability dimensions actually supported by the source. Never transfer a value between configurations by analogy.
- Record source identity, observation/effective date, exact quotation or machine-readable location, and the configuration mapping.
- Absence of a field or option from a selected configurator state is not evidence of `not_available`. That status requires an explicit exclusion, dash or other unambiguous source statement covering the exact scope.
- Distinguish current configurator observations from dated historical product facts. A current observation with no established historical validity must not replace a dated historical record.
- Check current master data and retained source evidence before proposing a new observation. Classify facts already represented correctly as already represented; do not create duplicates.
- Reuse previously extracted text, page ledgers and rendered evidence. Do not re-render, OCR or re-extract a source unless a specific evidence defect makes that necessary.

## Mandatory data-completion sequence

For a bounded missing-value audit:

1. inspect the current master data, existing gap analyses, source registry, configuration mappings and retained evidence before collecting anything again;
2. identify the exact configuration/attribute pair and determine whether a scalar value or availability record already exists;
3. classify the fact type and temporal target, then select the most suitable source using the rules above;
4. reuse existing verified evidence where available; otherwise inspect only the exact current official configurator state or relevant official documentary section needed to resolve the gap;
5. compare the candidate fact with all relevant existing observations and classify it as already represented, newly supported, conflicting, explicitly unavailable or unresolved;
6. add a master observation only when the exact configuration, value/status, date and provenance are supported;
7. preserve unresolved cases without guessing and update the existing gap ledger/report rather than creating a parallel report without need.

A full source-assimilation task remains subject to the separate full-document procedure below. A bounded gap check does not by itself promote a source to fully assimilated status.
 
## Mutable external source URLs

An external source URL is a locator, not an immutable source identity. A publisher or CDN may replace the bytes at the same URL while retaining the same filename or path.

For every dated source already archived in the repository:

1. The archived binary, its SHA-256 and its recorded file path are authoritative for that historical source.
2. Never re-download a historical edition from its old URL and assume the returned bytes are the original edition.
3. If a previously registered URL returns a different SHA-256, page count, effective date or source markers, treat the response as a distinct source/version and register it separately.
4. Preserve the original external reference for provenance, but record observed URL drift in the source notes and source-specific report.
5. Compare source versions using the exact archived binaries, not the current response from a mutable URL.
6. Do not overwrite historical master observations until the archived source bytes and relevant rendered page have been reverified.

A source registration check must fail closed when the manifest SHA-256, archive SHA-256, file size, document date or source registry identity disagree. A successful HTTP response or matching URL is never sufficient proof of historical source identity.

## Import-time archive integrity and path containment

A source used by a declarative master-data import must resolve to an archived file inside the repository. The importer must reject absolute paths, URL locators, parent-directory traversal, Windows drive/UNC paths and symlinks that resolve outside the repository. It must verify the exact archived bytes against the registered lowercase SHA-256 before planning, applying or verifying imported records.

The diagnostic flag `--skip-source-files` may be used only for non-mutating planning or controlled diagnostic/test workflows. It must never be combined with `--apply`. Skipping PDF text extraction does not skip archive-path or SHA-256 verification.

A source whose binary archive is pending or unavailable remains evidence-only until its exact bytes are archived and verified. A valid external URL, a hash recorded from an owner-supplied file, or a populated `file_path` field does not prove that the repository archive exists.

## Source lifecycle

Each documentary source has one of these coverage states:

- `registered` — identity, provenance and hash are recorded, but content has not been fully analysed;
- `partial_review` — selected sections were used for a bounded question or package;
- `fully_assimilated` — every page and relevant visual element was reviewed and all supported facts were inventoried;
- `fully_assimilated_with_deferrals` — complete review was performed, but named facts remain deliberately deferred because the current data model cannot preserve their context;
- `blocked` — complete review cannot be performed because the exact source bytes or readable pages are unavailable.

Registration, hash verification, a normalized slice or successful use in one migration does not by itself establish `fully_assimilated` status.

## Mandatory full-document procedure

Before a source becomes `fully_assimilated`, the maintainer must:

1. verify the exact document identity, date, market, version and SHA-256 when available;
2. review every page, including tables, footnotes, legends, symbols and embedded images;
3. create a section and page inventory;
4. extract every fact that may belong to the current DKB domain, not only facts needed by the active package;
5. record applicability boundaries such as model, grade, engine, gearbox, seat count, market, model year and observation date;
6. compare the complete fact inventory with master data, existing normalized snapshots and explicit non-import decisions;
7. classify every identified fact as imported, already represented, deferred with reason, contradictory, superseded or out of scope;
8. record exact page evidence for every proposed master-data mutation;
9. run a second-pass completeness check asking whether any table row, option, package, footnote or technical value remains unclassified.

## Evidence record requirements

A fact intended for master data must retain, directly or through a source-normalization artifact:

- canonical source code;
- document page number;
- document section or table name;
- exact configuration or applicability scope;
- observation or validity date;
- interpretation status and confidence;
- explicit distinction between absence from a selected configuration and unavailability in the product range.

A missing item in a saved-configuration PDF is not evidence of `not_available`. Full option availability must come from a price list, complete configurator option matrix or another source that explicitly covers unselected options.

## Visual-content rule

Parsed text alone is not sufficient when the source contains tables, symbols, layout-dependent applicability columns, footnotes, diagrams or text embedded in images. The rendered page must also be inspected.

## Migration gate

A migration based on a documentary source may proceed only when:

- the relevant fact has exact page-level evidence;
- the source coverage state is recorded;
- all competing sections of the same document have been checked for qualifications or contradictions;
- related supplied documents have been reconciled when they cover the same product state.

A migration may use a `partial_review` source only for a strictly bounded fact if the package explicitly records that the remainder of the document is unaudited. It must not close the source-assimilation task.

## Audit requirement for legacy sources

All PDF sources registered before this standard took effect must undergo a retrospective coverage audit. Until that audit is complete, prior data remains usable but is not assumed to prove complete extraction of the source.

The audit must produce:

- a canonical PDF inventory;
- a coverage state for every document;
- page/section coverage evidence;
- a list of omissions, contradictions and deliberate deferrals;
- bounded corrective packages for confirmed gaps.

## Definition of done

A source-assimilation package is complete only when:

- all pages and rendered visuals have been reviewed;
- every relevant fact is classified;
- page-level evidence is recorded;
- repository comparison is complete;
- corrective migrations are either completed or queued with an exact evidence boundary;
- tests and project-state checks pass.

## Session continuity

Every AI session must read this document before working with documentary sources. Conversation memory must never substitute for the source coverage registry or page-level audit artifacts.


## User-supplied source intake and persistence

A source upload is not a disposable conversation attachment. Before requesting a repeat upload, search current conversation files, persistent Library, Project files/knowledge and repository branches/commits/PRs. Check the source register and its official URL as well. Do not infer unavailability from the absence of an attachment in the current turn.

For every user-supplied source intended for DKB: (1) identify and verify the actual bytes, filename, byte length and SHA-256; (2) search for identical Library and repository copies; (3) retain the original in the Library if no identical copy exists; (4) archive it at the canonical repository source path when permitted; (5) register source ID, provenance, canonical path, byte length and verified hash; and (6) record any blocked step as action_required with the exact reason.

The repository is the canonical project archive; the Library is secondary. Reuse identical copies; do not create duplicates merely to satisfy a new upload request. A Git blob SHA is not a substitute for the SHA-256 of the original PDF bytes.

**No-repeat rule:** asking the Project Owner to upload a source again is the last recovery step, permitted only after the above locations have been checked and the exact bytes remain unavailable. State what was checked and why recovery failed. Never request a resend merely because session context or an earlier attachment reference was not carried forward.

## Deferred source gaps — non-value status

An unresolved source fact may be recorded in a source-specific deferred-gap ledger with the exact status **`Do sprawdzenia`**. This is a workflow status meaning that the fact has not yet been established; it is not a vehicle specification, equipment-availability state, price, quantity, or substitute for a missing master-data value.

Use this status to keep bounded packages moving when the unresolved item is not required to safely import the supported facts. Each ledger item must identify the source and subject, explain what remains unresolved, and state the next verification action. Preserve any known page references; do not invent page numbers or technical values.

Rules:
- Do not put `Do sprawdzenia` into typed master-data value or availability fields.
- Do not convert an unresolved item to `standard`, `optional`, `not_available`, zero, an empty technical value, or a guessed value.
- Keep the supported observations and their provenance separate from the unresolved item.
- A package may proceed with explicitly registered deferrals when all other acceptance criteria are met; the deferral itself must not be represented as a resolved source fact.
- Reopen a deferred item only when its source and exact applicability can be verified, or when the user explicitly prioritizes it.


## Source binary identity and capture preflight

Before capturing a documentary source, define its identity independently of its filename or search-engine representation. Record the expected model, market, model year, effective date, source URL, provenance class and distinguishing document markers. Record the SHA-256 and size of every known prior version so a revised source cannot silently overwrite or masquerade as an earlier one.

A live manufacturer URL, a cached/search-index representation and a dealer/distributor mirror are distinct evidence locations. Downloaded bytes determine the binary identity. A mirror may be used when its content is verified and the package permits it, but its actual host and provenance must remain explicit. Do not describe a dealer-hosted copy as a live manufacturer CDN response.

Before using an automated capture workflow, inspect its actual trigger, branch/path filters, permissions, artifact retention and available invocation mechanism. A workflow definition containing a manual-dispatch event does not prove that the current session can dispatch it or that a run occurred. If dispatch is unavailable, report the exact manual action required; do not imply that a merge automatically started the workflow.

For a captured PDF, retain the original bytes and independently verify the SHA-256, byte length, page count, first-page identity markers and comparison with registered versions. Store the verification result and missing-marker list in the capture manifest. A binary that fails identity verification may be retained only as a clearly labelled diagnostic artifact; it must not enter the canonical source archive or feed a master-data import. Do not make page count an acceptance condition until it has been checked against the actual document.

## Workflow completion is not source completion

A successful PR merge, a green PR quality workflow and a successful source-capture workflow are separate events. After merging a workflow or source package, verify Actions runs against the exact merge SHA and expected push event, inspect jobs and artifacts, and independently confirm the source branch, archive file and manifest. If no run exists, diagnose the trigger and permissions; never assume it ran. Source registration and master-data import remain blocked until the exact binary is durably archived and its identity is verified.

Every package report must distinguish implementation, commit, push, PR, exact-HEAD validation, merge, downstream workflow execution, binary archival, source registration and master-data import. Unobserved or failed stages remain incomplete/action-required.

## Capture manifest integrity and test boundary

A verified source-capture manifest is the machine-readable record for the captured binary. Its existing fields must be reused as the contract: source code and URL, market/model year/date, archive path, SHA-256, byte size, page count, verification status, expected first-page markers and missing-marker list. A sibling SHA-256 sidecar must identify the same digest and repository-relative archive path.

Before a verified capture is used by a package, \`python tools/dkb.py package-preflight\` checks the actual archived bytes against the manifest digest and byte length, checks the sidecar, and reconciles the manifest with the existing source-registry row. It also checks that the recorded page count is positive and that expected markers agree with the captured first-page text. The check does not re-open the PDF to recompute its page count or replace rendered page-by-page review.

The source registry's \`notes\` field remains human-readable explanatory provenance. Tests must not depend on an exact sentence, punctuation or editorial word order in that field. Test structured source facts and archive relationships instead. If a required fact is not represented in an existing canonical field, use a narrow semantic predicate until a separately reviewed schema change is justified; do not add duplicate metadata merely to satisfy a test.

Positive regression cases must show that equivalent evidence with different explanatory wording still passes. Negative cases must show that a missing marker, mismatched sidecar, missing archive, or altered binary fails. Passing this preflight does not establish that every page has been assimilated or that any price/technical value has been imported correctly.

## Source-registry metadata comparison

The data/master/sources.csv registry is canonical for structured source identity. Import specifications may repeat those fields for reviewability, but importer comparisons must use tools/source_registry_contract.py and exclude only the free-form notes field. Notes are explanatory provenance, not source identity; wording or punctuation edits must not block a valid import. SHA-256, archive path, document date, market, source code and all other structured identity fields remain strict and fail closed.

Add positive tests (editorial notes differ, structured identity still matches) and negative tests (a changed digest or other identity field is rejected).

## Candidate status is not evidence status

Automated PDF inventories, OCR/text extraction, image inventories and search results create **review candidates**, not verified source facts. Their counts, labels, extracted text and page thumbnails are navigation aids only.

Use explicit, non-interchangeable review states for every candidate or bounded candidate group:

- `unreviewed_candidate`: discovered mechanically; no source claim is accepted.
- `page_reviewed`: the exact source page or relevant rendered visual has been inspected; this alone does not establish applicability or importability.
- `evidence_verified`: wording, table cell, footnote, symbol or visual has been checked against the exact source; page reference, source identity and applicability are recorded.
- `reconciled_existing`: verified evidence was compared with current master data and is already represented correctly; no duplicate import is permitted.
- `import_candidate`: verified evidence is a genuine current-master gap with exact configuration applicability and provenance; it still requires the package's import approval and validation.
- `imported`: the accepted observation is present in canonical master data and linked to its import receipt/commit.
- `deferred_unresolved`: evidence is ambiguous, conflicting, outside scope or not safely representable; preserve the reason and next verification action.

Rules:

1. Never promote a candidate because it appears in an inventory report, extracted text, a generated summary or a successful workflow artifact.
2. A page-level review is not the same as a complete document review. Record uncovered pages, visuals, footnotes and deliberate exclusions explicitly.
3. Import requires both exact source verification and a current-master gap check. A source-backed fact already present in master data is `reconciled_existing`, not an import candidate.
4. Contradictions and unresolved semantics remain `deferred_unresolved`; do not choose the most convenient interpretation or silently discard the conflicting evidence.
5. Reports must expose the number of candidates in each state. Never describe a candidate count as a count of verified facts, accepted observations or importable records.
6. A successful inventory/capture workflow proves only that its declared workflow steps completed. It does not prove that the document's content was visually reviewed or assimilated.
7. When source-page visual inspection or current-master comparison is unavailable, stop the affected promotion/import step. Continue only with independent documentation or code review and state the exact limitation.

These states describe evidence workflow progress; they must not be written into typed vehicle master-data values or availability fields.


## Temporal role: current edition versus historical edition

For every model/year/market, select one current cennik edition using the source priority manifest `data/source_intake/official_cennik_source_priority_20261215.json`. This temporal role is independent of the source registry lifecycle status.

- `current`: latest verified dated cennik selected for the exact model-year and market; primary basis for prices, commercial versions and other facts explicitly stated by that edition within its validity scope. It is not a blanket override for current configurator-only availability or configuration dependencies.
- `historical`: an earlier edition retained for price history, product-change analysis and provenance. It must not block current-edition completion merely because its archive/hash/page receipt is incomplete.
- A newer cennik may repeat unchanged prices or technical tables. Reuse existing master facts rather than creating duplicates, but record that the newer source explicitly confirms the value and date. For current equipment or configuration state not covered by the cennik, use the fact-specific current-configurator rule above.
- If the newer cennik states that its technical table is valid as of an earlier date, retain that section-level date and reuse the matching earlier technical source; do not assign the cover date to every fact.
- Historical observations and source files are never deleted or overwritten merely because a newer edition exists.

**Important schema distinction:** `data/master/sources.csv.status` is a lifecycle field and its allowed value is `active` only. It does not mean the source is the newest edition. Never set it to `historical`; temporal roles belong in the priority manifest. A historical source with missing SHA-256 is retained as historical and non-blocking when the selected current edition has verified bytes.

The current source selector is tested by `tests/test_official_cennik_source_priority.py`. When a new official cennik is registered, update the selector and test in the same PR. This selector establishes the current cennik edition only; it does not demote the current official configurator as the preferred source for current configuration/equipment facts absent from that cennik.

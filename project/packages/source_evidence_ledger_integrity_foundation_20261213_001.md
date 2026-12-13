# Shared Source Evidence Ledger and Import Reconciliation Contract

**Package ID:** `source_evidence_ledger_integrity_foundation_20261213_001`  
**Status:** implementation in progress  
**Kind:** evidence integrity foundation  
**Base context:** Sandero brochure gap-closure receipt and the existing PDF candidate ledger

## Objective

Turn the existing evidence-record pattern into a reusable, executable contract without creating a parallel candidate ledger or re-extracting source pages. A completed source-backed report must reconcile accepted evidence records to canonical declarative import rows in a strict one-to-one relationship.

## Existing evidence reused

- `data/reporting/official_dacia_pdf_candidate_ledger.json` remains the canonical candidate-ID/excerpt inventory.
- `data/reporting/sandero_brochure_gap_closure_20261212_001.json` provides a completed real-world evidence/import example: 12 accepted evidence records, 12 imported master rows and five declarative import specs.
- `tools/import_configuration_values.py` remains authoritative for import-spec semantics, source/configuration links, generated identifiers and master-row parity.
- `data/master/sources.csv` remains authoritative for structured source identity.

No source PDF is re-extracted and no master data is changed by this validator package.

## Shared evidence record contract

Each accepted record must retain:

- stable `evidence_id` and disposition `accepted`;
- one or more stable candidate IDs from the existing candidate ledger;
- source code, repository path and SHA-256 matching the canonical source registry;
- physical PDF page index and printed page as separate fields;
- section, exact source excerpt and interpretation;
- exact configuration and attribute codes, value and unit;
- prior-master match/disposition;
- exact import-spec path, generated import-row code and resulting master record ID.

Candidate IDs may legitimately support more than one accepted fact when one source excerpt establishes multiple attributes. Duplicate candidate IDs are rejected only within a single evidence record, not across the whole report.

## Executable gate

`tools/source_evidence_ledger.py` validates completed reports by:

1. checking source identity against `data/master/sources.csv`;
2. validating required evidence fields, candidate-ID syntax, page identity and unique evidence/import identifiers;
3. requiring exact accepted-evidence/imported-record bijection;
4. loading each referenced import spec and reusing `tools/import_configuration_values.py` for canonical import semantics and applied-row checks;
5. comparing evidence configuration, attribute, value, physical page, excerpt, generated row code and master ID to the declarative spec and imported receipt;
6. rejecting import-spec rows that have no accepted evidence record.

The validator is read-only. It does not create import specs, alter master data, approve ambiguous evidence or infer applicability.

## Regression coverage

`tests/test_source_evidence_ledger.py` exercises the existing Sandero report as a positive integration fixture and verifies rejection of:
- an accepted fact with no imported row;
- a value that disagrees with the canonical import spec;
- duplicate evidence identifiers.

## Boundaries and next work

This first increment enforces the accepted-evidence-to-import-row bijection for completed configuration-value evidence reports. It does not yet:
- validate every historical report format;
- resolve evidence for availability/range/price imports;
- prove candidate-ID membership against every candidate-ledger backend entry;
- automate source/page/candidate no-repeat checks;
- perform source extraction or import execution.

After focused tests and full required CI pass, integrate the validator into the normal quality gate and update the canonical state/report receipt. Keep the next source/data import paused until the contract is merged and applied to the next package.

# Source-First Extraction Workflow

**Project:** Dacia Knowledge Base (DKB)  
**Status:** Active  
**Effective from:** 2026-09-20

## Purpose

This document defines the mandatory operational order for extracting vehicle data from official Dacia price lists, brochures and interactive configurators.

The goal is to prevent a live configurator from becoming an accidental replacement for a dated documentary source and to prevent duplicate extraction of facts that are already covered by the primary source.

## Source selection by fact type

Do not apply a rigid global ranking. Select the best official source for the information being established and the time period it describes:

- **Current configuration and equipment state:** use the current official Polish configurator (including R-PLUG where applicable) for exact current availability, packages, option dependencies and configuration-specific facts missing from the already-reviewed cennik. Verify and record the complete selected configuration and observation date.
- **Technical specifications:** prefer an official brochure, technical sheet or homologation document when it gives a more precise, dated value and clear applicability. Use the configurator for genuine omissions or when it is the best exact-configuration source.
- **Prices, commercial versions and option prices:** use the applicable official Polish cennik. It also remains authoritative for other facts it explicitly states within its validity period.
- **Historical facts:** retain the dated source that establishes the historical product state. A current configurator observation must not silently replace it.
- **Other facts:** use another official source when its scope and date are explicit; non-official sources require explicit package permission and clear labelling.

The best source depends on fact type, exact configuration and temporal target. Where sources disagree, reconcile their dates, applicability and precision; retain the conflict and provenance rather than mechanically choosing one source class. Reuse repository evidence and do not repeat completed extraction. If the applicable cennik has already been checked and does not contain the missing fact, proceed to the source best suited to that fact instead of re-reading the cennik.

For every candidate fact, verify the exact model, market, version, engine/fuel, transmission, seat count and other relevant selectors. Record source identity, exact evidence, observation/effective date and configuration mapping. An omitted item is not `not_available`; that status requires an explicit source statement covering the exact configuration.

## Mandatory extraction sequence

Every gap-completion package follows this sequence:

### 1. Establish the exact gap before collecting evidence

- Inspect the current configuration, attribute, value, availability, source and source-to-configuration registries.
- Reuse existing gap reports, source captures, page ledgers, extracted text and prior browser observations.
- Check whether the exact configuration/attribute pair already has a value or availability record.
- Treat old reports as navigation aids only until their date and counts have been reconciled with current `main`.

### 2. Classify the fact and its temporal target

Identify whether the missing item is a current configuration/equipment state, a technical specification, a price/commercial version, or a historical fact. Record the exact model, grade, engine/fuel, transmission, seat count, market and observation/validity period that must be established.

### 3. Select the best source for that fact

Apply the source-selection rules above:

- For current configuration, equipment, package and availability gaps absent from the already-reviewed cennik, inspect the current official Polish configurator/R-PLUG, but only where the exact configuration can be verified.
- For technical specifications, prefer the official brochure, technical sheet or homologation documentation when it is more precise and has explicit applicability; use the configurator for genuine omissions or exact current configuration details.
- For prices, commercial versions and option prices, use the applicable official Polish cennik. Use it for other facts only where it explicitly states them.
- For historical facts, retain the dated source that establishes the historical state.
- Use other official sources when their scope is explicit; use non-official sources only when package scope permits.

If a relevant cennik has already been checked and contains no value for the gap, do not repeat its extraction. Proceed to the best source for the missing fact.

### 4. Verify exact configuration and preserve evidence

For configurator evidence, record the selected model, grade, engine/fuel, transmission, seat count and all other selectors that affect applicability, plus the observation date, visible section and exact displayed text. For documentary evidence, record the exact page/table/footnote and the source revision/date. A saved configurator PDF is a dated snapshot of the configuration it actually contains; do not describe it as a live observation.

### 5. Reconcile against all retained observations

Classify each candidate as already represented, newly supported, changed/current-web observation, conflict, explicitly unavailable or unresolved. Reconcile by temporal relevance, exact applicability and source precision. Retain material conflicts and their provenance; do not silently overwrite older dated facts.

### 6. Write back only supported facts

Import a fact only when its exact configuration, value/status, date and source provenance are established and the current master has a genuine gap. Reuse existing source registrations and mappings where possible. Do not create duplicates.

### 7. Preserve unresolved boundaries

Absence from a cennik, brochure, saved PDF or selected configurator state is not by itself proof of `not_available`. That status requires an explicit exclusion or equivalent evidence covering the exact configuration. Keep unsupported facts unresolved and update the existing gap ledger/report where possible rather than creating a parallel report.

## Special rule for price and equipment data

For prices, commercial versions, option prices and equipment facts explicitly stated by the applicable cennik:

- use the dated official Polish cennik that covers the relevant market and validity period;
- retain its exact labels, values, conditions and configuration scope;
- use current configurator prices only as current-web observations unless their effective date is established.

For current equipment, packages, option dependencies and availability:

- use the current official Polish configurator/R-PLUG for exact current configuration states that are not stated in the already-reviewed cennik;
- do not repeat cennik extraction when the relevant cennik has already been checked and contains no value for the gap;
- use a dated cennik as the historical baseline for the equipment facts it explicitly establishes, without treating it as a blanket source for current configurator-only states.

Absence from a cennik, matrix or selected configurator state is not by itself evidence of `not_available`. That status requires an explicit exclusion or equivalent evidence covering the exact configuration.

## Special rule for technical specifications

Prefer an official brochure, technical sheet or homologation document when it gives the most precise value, unit, measurement basis and applicability for the relevant period. Use the current configurator when the technical fact is absent from those documents or when it is the best source for an exact current configuration. If multiple sources provide the same fact, retain the appropriate historical/current observation and avoid duplicate master records.

## Completion criteria

A configuration gap-audit task is complete only when:

1. the current master and retained evidence have been reconciled for the declared configuration scope;
2. every candidate gap has been classified as already represented, supported and imported, changed/current-only, conflicting, explicitly unavailable or unresolved;
3. the best source for each fact type and temporal target has been used, with exact configuration applicability;
4. every accepted master mutation has source/date/evidence provenance;
5. no fact was transferred between configurations or duplicated because multiple sources contained it;
6. omissions have not been converted into `not_available`;
7. the existing gap analysis/ledger has been updated or its remaining staleness/limitations explicitly recorded.

A source is considered fully assimilated only under the separate full-document procedure in `SOURCE_ASSIMILATION_STANDARD.md`; a bounded gap audit does not claim complete document assimilation.

## Prohibited shortcuts

Do not:

- apply one rigid source ranking to every fact type or time period;
- use a current configurator observation to overwrite a dated historical fact without established temporal validity;
- repeat a cennik/PDF extraction already completed and retained in the repository;
- treat a saved configurator PDF as a live current observation;
- copy a configurator value into master without exact configuration matching and a genuine master-data gap;
- transfer facts between models, versions, engines/fuels, transmissions, seat counts or markets;
- infer `not_available` from omission in any source or selected configurator state;
- silently discard conflicting observations or their provenance;
- create a parallel report or duplicate master fact when an existing ledger/record can be updated or reused.

## Relationship to existing governance

This workflow supplements:

- `project/SOURCE_ASSIMILATION_STANDARD.md` — complete documentary-source coverage;
- `project/WORKFLOW_PROFILES.md` — execution and recovery workflow;
- `project/state.json` — canonical current package and execution state;
- `project/DECISIONS.md` — approved data-model decisions.

Where source evidence and workflow documentation differ, the exact source evidence and approved decisions remain authoritative for domain facts; this document governs the order in which evidence is collected and reconciled.

## End of document

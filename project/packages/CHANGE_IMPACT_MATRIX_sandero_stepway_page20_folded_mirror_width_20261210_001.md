# Change impact matrix — Stepway folded-mirror width

Package ID: sandero_stepway_full_brochure_source_to_master_reconciliation_20261126_001  
Status: ready_for_import  
Scope: Resolve page-20 DIM-004 mirror-state ambiguity and add the missing folded-mirror width for the five exact brochure-linked Stepway Eco-G 120 configurations.

## Evidence and source precedence

- Primary numeric source: PDF/Broszury/DACIA SANDERO STEPWAY broszura 20260202.pdf, page 20. The value 1853 mm is taken from this archived brochure.
- Semantic cross-check: project/sources/dacia-pl-sandero-stepway-technical-comparison-mirror-width-20261210.json, captured 2026-12-10 from the official Dacia Stepway technical comparison. It explicitly labels 1853/2012 mm as mirrors folded/unfolded.
- Existing master values are preserved: overall_width=1784 mm (body width excluding mirrors) and overall_width_with_mirrors=2012 mm (mirrors unfolded).
- The official web page is not used as the numeric value source. No configurator evidence is used for colours or surcharges.

## Intended master changes

| File | Change |
|---|---|
| data/master/attributes.csv | Add overall_width_with_mirrors_folded (integer, mm); clarify overall_width_with_mirrors as unfolded. |
| data/master/sources.csv | Register one official Dacia web snapshot used only for semantic clarification. |
| data/master/configuration_attribute_values.csv | Add five 1853 mm observations dated 2026-02-02, sourced from brochure page 20. |
| data/master/source_configurations.csv | No change; the brochure is already linked to all five exact target configurations. |
| Other models/configurations | No change; no projection outside the five Stepway Eco-G 120 configurations. |

## Exact configuration scope

- sandero_stepway_iii_essential_ecog120_manual
- sandero_stepway_iii_expression_ecog120_manual
- sandero_stepway_iii_expression_ecog120_automatic
- sandero_stepway_iii_extreme_ecog120_manual
- sandero_stepway_iii_extreme_ecog120_automatic

## Validation

- Require existing 1784 mm body-width and 2012 mm unfolded-mirror values for every target configuration.
- Require the brochure source to be registered and linked to all five configurations.
- Require one new attribute, one semantic web source, and exactly five 1853 mm observations.
- Preserve all existing 2012 mm values; reject partial or duplicate imports.
- Regenerate dependent reporting and repository baselines before creating the data PR.

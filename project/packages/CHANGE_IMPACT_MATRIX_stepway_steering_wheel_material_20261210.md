# Change-impact matrix — Stepway Eco-G 120 steering-wheel material

**Date:** 2026-12-10  
**Package:** `sandero_stepway_full_brochure_source_to_master_reconciliation_20261126_001`  
**Branch:** `data/stepway-steering-wheel-material-import-20261210`  
**Base main:** `d586d21f729e5f44576cbeed1ed3141f797d7b50`

## Scope

Import only the source-stated steering-wheel material for four exact Stepway Eco-G 120 Expression/Extreme configurations. The current CI diagnostic artifact from Quality run `48617427877` identifies these four configurations as missing `steering_wheel_material` in the declared completeness scope.

The exact saved configurator PDF page ledger already contains the page-3 text for each configuration. No PDF was reopened, re-extracted or re-reviewed.

## Imported observations

| Configuration | Value ID | Value | Source code | PDF page |
|---|---:|---|---|---:|
| `sandero_stepway_iii_expression_ecog120_manual` | 9035 | `eco_leather` | `src_pl_cfgpdf_sandero_stepway_iii_expression_ecog120_manual_20260809` | 3 |
| `sandero_stepway_iii_expression_ecog120_automatic` | 9036 | `eco_leather` | `src_pl_cfgpdf_sandero_stepway_iii_expression_ecog120_automatic_20260809` | 3 |
| `sandero_stepway_iii_extreme_ecog120_manual` | 9037 | `eco_leather` | `src_pl_cfgpdf_sandero_stepway_iii_extreme_ecog120_manual_20260809` | 3 |
| `sandero_stepway_iii_extreme_ecog120_automatic` | 9038 | `eco_leather` | `src_pl_cfgpdf_sandero_stepway_iii_extreme_ecog120_automatic_20260809` | 3 |

Each source explicitly states: **“kierownica pokryta skórą ekologiczną”**. The four source records and their configuration relationships already exist in the source registry.

## Source precedence and exclusions

- The archived MY26 cennik already records the eco-leather steering-wheel feature as standard for Expression/Extreme and optional for Essential. This is used as a consistency check, not as a substitute for the scalar material observation.
- Exact 2026-08-09 configuration PDFs are used only because the scalar `steering_wheel_material` value was missing. The existing page-3 ledger is the extraction source.
- Essential configurations are untouched; their existing `foam` material observations remain authoritative for the standard configuration.
- No values are projected to Sandero, Stepway TCe 110, Jogger, Duster, Bigster or Spring.
- No colour, surcharge, optional-package or accessory compatibility facts are inferred.

## Repository impact

| Area | Change |
|---|---|
| `configuration_attribute_values.csv` | +4 source-linked scalar observations, IDs 9035–9038 |
| Attributes / sources / source-configuration links | No new records; all are already registered |
| Configuration scope | No scope expansion |
| Tests | One focused unit test; checks exact four-config scope and idempotency |
| Baseline | 2073 tests, 24238 CSV rows, 9007 configuration values |
| Generated Stepway reconciliation report | Remains `needs_review` because its input fingerprints changed; package closure is not claimed |

## Verification gate

The new test runs the existing importer against a temporary copy of the master, verifies exactly four additions, and repeats the import to prove idempotency. Merge only after all six required checks pass on the exact final PR head and the PR is current with `main`.

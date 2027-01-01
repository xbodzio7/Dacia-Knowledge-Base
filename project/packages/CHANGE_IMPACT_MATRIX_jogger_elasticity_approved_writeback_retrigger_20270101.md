# Change-impact matrix — approved Jogger elasticity write-back repair

## Package identity

- Package: jogger_expression_ecog120_automatic_elasticity_20261227_001
- Repair package: jogger_elasticity_approved_writeback_retrigger_20270101
- Base: current main at PR creation
- Scope: align protected write-back validation with the already-approved import spec's reserved row IDs and regenerate the dependent missing-data report during write-back.

## Change inventory

| Entity type | Exact IDs / paths | Added | Changed | Removed | Evidence / reason |
|---|---|---:|---:|---:|---|
| Protected write-back workflow | .github/workflows/dkb-ae-approved-import-writeback.yml | 0 | 1 | 0 | The exact approved import spec uses IDs 9371–9374; IDs 9354–9357 are already occupied by later verified observations. The write-back guard must validate the reserved range. |
| Approved receipt | project/packages/jogger_expression_ecog120_automatic_elasticity_20261227_001/import-approval.json | 0 | 1 | 0 | Preserve the exact package ID, manifest path, manifest SHA-256 and approval token; append only the retrigger rationale. |
| Approved import package | project/packages/jogger_expression_ecog120_automatic_elasticity_20261227_001/import-manifest.json; project/packages/jogger_expression_ecog120_automatic_elasticity_20261227_001/proposed_import_specs/elasticity_80_120.json | 0 | 0 | 0 | Existing exact four-row import and manifest remain unchanged; no new values or scope changes. |
| Dependent missing-data report | data/reporting/existing_configuration_missing_data_analysis.json; data/reporting/existing_configuration_missing_data_analysis.md; data/reporting/existing_configuration_missing_data_analysis.metadata.json | 0 | 0 | 0 | Regenerate after the trusted import so four exact configuration/fuel observations are reflected in the committed report. |
| Master data | data/master/configuration_attribute_values.csv; all other importer target tables | 0 | 0 | 0 | This repair PR does not write master data. The separate protected importer will apply only the exact previously approved four-row spec. |
| Project state / publication | project/state.json; README.md; CHANGELOG.md; version tags and release assets | 0 | 0 | 0 | No project completion or release is claimed in this repair PR; version 1.22.0 remains paused. |

## Change-impact matrix

| Area | Required evidence | Result (PASS / FAIL / N/A) | Evidence (command: ... / artifact: ...) | Notes / unresolved items |
|---|---|---|---|---|
| Approval identity | Exact package, manifest digest and approval token preserved | PASS | artifact: project/packages/jogger_expression_ecog120_automatic_elasticity_20261227_001/import-approval.json | No approval scope, source or value change |
| Import identity | Four exact values, source, fuel, gear and configuration contexts preserved | PASS | artifact: project/packages/jogger_expression_ecog120_automatic_elasticity_20261227_001/proposed_import_specs/elasticity_80_120.json | Import spec uses reserved IDs 9371–9374; IDs 9354–9357 are already occupied |
| Write-back guard | Protected workflow validates the exact reserved ID range | PASS | artifact: .github/workflows/dkb-ae-approved-import-writeback.yml | Guard still verifies four appended rows and exact values |
| Report freshness | Missing-data analysis regenerated after the trusted import | PASS | command: python tools/existing_configuration_missing_data_analysis.py --reports-only | The write-back PR will include regenerated JSON, Markdown and metadata |
| Master-data delta | No direct master write in this repair PR | N/A | artifact: data/master/configuration_attribute_values.csv | Actual import remains isolated to the protected approved-import workflow |
| Branch protection | No branch protection or required-check setting changes | PASS | artifact: .github/workflows/dkb-ae-approved-import-writeback.yml | Existing required checks remain unchanged |
| Release assets | Publication remains separately authorized | N/A | artifact: .github/workflows/dkb-ae-approved-import-writeback.yml | No tag, release or 1.22.0 publication |
| CI | Required checks pass on the exact final PR head | N/A | artifact: .github/workflows/quality.yml | Merge only after all six required checks pass on one exact head SHA |

## Closure

- Final tested head SHA: pending
- Required checks: Python 3.10, Python 3.13, Python 3.14, Package workflow / Windows, Generated documentation / documentation-baseline --check, Repository state / project-state --check
- Unresolved: the approved package still requires its protected apply and write-back run after this repair merges.
- No master data is changed by this PR.
- Version 1.22.0 remains paused.

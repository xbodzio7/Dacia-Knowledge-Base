# Striker MY26 equipment matrix — pages 3–5

- Package: `striker_my26_equipment_page3_5_matrix_import_20261209_001`
- Source: official Polish Striker MY26 cennik, effective 2026-11-02
- Archive: `PDF/Cenniki/striker-price.pdf`
- SHA-256: `d9e1e874ceaf2b65faf37650ad7be4b9a7c9710ee1d09cbdee5856c286e62d35`
- Exact configurations: 11
- Canonical equipment attributes: 62
- Imported availability observations: **682**
- Source pages: 3 (grade summaries), 4 (equipment matrix), 5 (named package composition)

## Result

| Status | Records |
|---|---:|
| Standard | 514 |
| Not available | 82 |
| Optional | 4 |
| Package-only | 82 |
| **Total** | **682** |

The 682 records cover the 11 exact configurations already registered against the source. Grade-level matrix cells are expanded only to configurations of the matching grade. No configurations or source relationships were inferred.

## Key applicability controls

- **HDC:** Expression and Journey are marked only “w wersji 4x4”; the standard state is assigned only to the exact Hybrid 150 4x4 configuration. Extreme's unqualified standard marker is retained for its three listed configurations.
- **Passenger-seat height adjustment:** the source explicitly excludes 48 V models. Only Extreme/Journey Hybrid 155 (280 V) receive standard status.
- **Package-only features:** named descriptions on page 5 support package status for components of Winter/Winter Plus, Techno/Techno 2 and City/City 2. Package components are not promoted to standard.
- **Fog lights:** Expression's printed optional marker is preserved as optional; Extreme/Journey are standard.
- **P marker:** the separate heated washer nozzles/windscreen row remains unresolved. It is not mapped or reinterpreted by this package.

## Exclusions

No wheel-design/tyre-fitment, decorative-trim, colour, technical scalar or page-2 narrative data were imported. No configurator or brochure sources were used. Existing page-5 commercial item and package price mappings were reused without duplication.

## Reproducible artifacts

- `data/imports/striker_my26_equipment_page3_5_20261102.csv`
- `tools/import_striker_equipment_availability.py`
- `tests/test_striker_equipment_availability.py`
- `data/reporting/striker_my26_equipment_page3_5_matrix_import_20261209_001.json`

Status: package prepared for exact-head quality validation.

## Report freshness metadata

Report ID: striker_my26_equipment_page3_5_matrix_import_20261209_001
Generated: 2026-12-10T00:00:00Z
Analysed commit: 709f87a73fe6014c05479ae525cfbd7aab11353d
Status: historical
Scope: Completed Striker MY26 Polish cennik equipment availability import: 682 dated observations across 62 canonical boolean attributes and 11 exact configurations, limited to printed pages 3–5; unresolved P marker remains excluded.

# Striker MY26 — page-4 upholstery import and page-6 residual crosswalk

**Package ID:** `striker_my26_page4_upholstery_variant_20261224_001`  
**Status:** one-operation proposed import plan; no master-data writes  
**Source:** official Polish Striker MY26 cennik, effective 2026-11-02  
**Source code:** `src_pl_striker_price_my26_20261102`

## Current import operation — page 4 upholstery

The retained, provenance-verified page-4 render contains one explicit `Tapicerka` row with four grade columns. Three fragmented Ollama candidates were reconciled to that row by inspecting the existing render and matching the exact retained page text. The grade-to-configuration mapping is explicit in the existing 11-configuration registry:

| Grade | Canonical value | Configurations |
|---|---|---:|
| Essential | specjalna czarna tapicerka materiałowa | 1 |
| Expression | specjalna czarno szara tapicerka materiałowa | 4 |
| Extreme | specjalna tapicerka z czarno‑niebieskiego tworzywa MicroCloud | 3 |
| Journey | specjalna tapicerka z czarno‑niebieskiego tworzywa MicroCloud | 3 |
| **Total** | | **11** |

The grade suffix (e.g. `w wersji expression`) is retained in each row's `source_text` and provenance notes, but not duplicated in the canonical upholstery value.

The active `upholstery_variant` attribute already exists. No value exists for any Striker configuration in the current master snapshot. The single import operation proposes exactly 11 missing scalar values, with IDs 9327–9337.

## Page-6 crosswalk retained for the next sequential packages

The page-6 source render and text were reviewed and hash-bound. The following two mappings are source-backed and have no existing Striker observations, but they are intentionally not included as import operations in this package:

### Drive type

The technical table states four powertrain columns:

| Powertrain | Source value | Canonical enum |
|---|---:|---|
| mild hybrid-G 140 manual | 4X2 | `4x2` |
| mild hybrid-G 140 automatic | 4X2 | `4x2` |
| hybrid 150 4x4 automatic | 4X4 | `4x4` |
| hybrid 155 automatic | 4X2 | `4x2` |

The exact source label `rodzaj napędu` is a verified alias to active `drive_type`; the controlled enum includes neutral `4x2` and `4x4` values. No axle is inferred. This maps to 11 configurations (8 × `4x2`, 3 × `4x4`).

### Fuel type — exact LPG/petrol subset

The exact source row `Rodzaj paliwa` states `benzyna + LPG` for the two mild hybrid-G 140 columns. The verified source alias maps to active `fuel_type`, and the existing canonical configurator importer maps the exact phrase `benzyna + lpg` to `lpg_petrol`. This yields five values across the five mild hybrid-G 140 configurations.

The hybrid 150/155 entries use `benzyna + elektryczny` and split petrol/electric subcolumns. That phrase is not covered by the established exact fuel-type mapping, so those six configurations are deliberately deferred.

### Why these page-6 imports are sequential

The generic scalar importer validates the first missing ID against the current master snapshot for each operation. It does not allocate IDs across multiple same-table operations in one plan-only manifest. Therefore, the page-6 crosswalks are retained as review evidence, not bundled as parallel import operations:

1. Apply the current page-4 upholstery operation through the protected approval/write-back gate (IDs 9327–9337).
2. Only after that apply is verified, create and plan the page-6 `drive_type` operation (next IDs 9338–9348).
3. Only after the drive-type apply is verified, create and plan the page-6 LPG/petrol `fuel_type` operation (next IDs 9349–9353).

This avoids duplicate IDs and false plan failures. The page-6 evidence receipts are preserved so no extraction or analysis needs to be repeated.

## Other residual deferrals

- Bumper lower-cladding, mirror-cap, door-handle and vent-surround colours remain deferred: `exterior_color` means body paint and is not interchangeable with these trim finishes.
- Passenger-seat lumbar adjustment remains deferred because no dedicated active canonical attribute exists.
- AFU remains deferred because no exact active canonical attribute has been verified.
- Existing airbag and Rescue Code availability records are already present and are not duplicated.
- Existing passenger-seat height-adjustment availability is already represented with the source's 48 V exclusion.
- Other page-5/page-6 engine, gearbox, fuel, performance, emissions, capacity and mass candidates are retained as crosswalk evidence; existing master observations/ranges are not duplicated.

## Safety

The current import plan has one operation and 11 rows. It is plan-only: no master CSV mutation and no importer apply. No PDF extraction/rendering, Ollama rerun, candidate regeneration, attribute creation or configuration change is performed by this package.

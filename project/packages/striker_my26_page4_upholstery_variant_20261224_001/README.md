# Striker MY26 — residual page 4 and page 6 facts

**Package ID:** `striker_my26_page4_upholstery_variant_20261224_001`  
**Status:** proposed import plan; no master-data writes  
**Source:** official Polish Striker MY26 cennik, effective 2026-11-02  
**Source code:** `src_pl_striker_price_my26_20261102`

## Findings

### 1. Page 4 — upholstery variant

The retained, provenance-verified page-4 render contains one explicit `Tapicerka` row with four grade columns. Three fragmented Ollama candidates were reconciled to that row by inspecting the existing render and matching the exact retained page text. The grade-to-configuration mapping is explicit in the existing 11-configuration registry:

| Grade | Canonical value | Configurations |
|---|---|---:|
| Essential | specjalna czarna tapicerka materiałowa | 1 |
| Expression | specjalna czarno szara tapicerka materiałowa | 4 |
| Extreme | specjalna tapicerka z czarno‑niebieskiego tworzywa MicroCloud | 3 |
| Journey | specjalna tapicerka z czarno‑niebieskiego tworzywa MicroCloud | 3 |
| **Total** | | **11** |

The grade suffix (e.g. `w wersji expression`) is retained in each row's `source_text` and provenance notes, but not duplicated in the canonical upholstery value.

### 2. Page 6 — drive type

The retained page-6 technical table states four powertrain columns in order:

| Powertrain | Source value | Canonical enum |
|---|---:|---|
| mild hybrid-G 140 manual | 4X2 | `4x2` |
| mild hybrid-G 140 automatic | 4X2 | `4x2` |
| hybrid 150 4x4 automatic | 4X4 | `4x4` |
| hybrid 155 automatic | 4X2 | `4x2` |

The exact source label `rodzaj napędu` is already registered as a verified source-specific alias to the active `drive_type` attribute. The controlled enum `data/master/enums/drive_types.csv` explicitly includes neutral `4x2` and `4x4` values. No axle is inferred from 4x2. The four powertrain columns map to all 11 existing Striker configurations: 8 with `4x2`, 3 with `4x4`.

### 3. Page 6 — LPG/petrol fuel type

The source row `Rodzaj paliwa` explicitly states `benzyna + LPG` for both mild hybrid-G 140 powertrain columns. The exact source label is a verified alias to the active `fuel_type` enum. The existing canonical configurator importer already normalizes the exact phrase `benzyna + lpg` to the controlled value `lpg_petrol`. This yields five values across the five registered mild hybrid-G 140 configurations.

The page-6 hybrid 150/155 entries use `benzyna + elektryczny` and split petrol/electric subcolumns. That phrase is not covered by the established exact fuel-type mapping, so this package deliberately defers those six configurations instead of guessing that they mean `hybrid`.

## Duplicate and scope checks

- The active `upholstery_variant`, `drive_type` and `fuel_type` attributes already exist; no new attribute is created.
- No observation for any of these three attributes exists for the applicable Striker configurations in the current master snapshot.
- The package proposes exactly 27 scalar values: 11 upholstery variants, 11 drive types and 5 LPG/petrol fuel types.
- The three ID ranges are contiguous and non-overlapping: 9327–9337, 9338–9348 and 9349–9353.
- All source/configuration links are checked by the canonical importer.
- The drive-type and fuel-type values are validated against their active controlled enums.
- The existing 682-row equipment availability import and 423 technical observations remain unchanged.
- The import plan is compiled through the trusted manifest builder and is plan-only. It does not apply the importer or write to master data.

## Explicit deferrals

- Bumper lower-cladding, mirror-cap, door-handle and vent-surround colours remain deferred: the existing `exterior_color` attribute means body paint and is not semantically interchangeable with these trim finishes.
- Passenger-seat lumbar adjustment remains deferred because no dedicated active canonical attribute exists; it must not be conflated with driver lumbar adjustment or generic passenger-seat adjustment.
- AFU remains deferred because no exact active canonical attribute has been verified.
- Hybrid 150/155 fuel descriptions remain deferred until a source-faithful enum mapping is formally established.
- Existing airbag and Rescue Code availability records are already present and are not duplicated.
- Existing passenger-seat height-adjustment availability is already represented with the source's 48 V exclusion.
- Other page-5/page-6 engine, gearbox, fuel, performance, emissions, capacity and mass candidates are retained as crosswalk evidence; existing master observations/ranges are not duplicated.

## Safety

No PDF extraction/rendering, Ollama rerun, candidate regeneration, attribute creation, configuration change, or master-data write is performed by this package. The original source artifact and page-text receipts are hash-bound.

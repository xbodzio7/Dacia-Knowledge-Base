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

## Duplicate and scope checks

- The active `upholstery_variant` and `drive_type` attributes already exist; no new attribute is created.
- No `upholstery_variant` or `drive_type` observation exists for any of the 11 Striker configurations in the current master snapshot.
- The package proposes exactly 22 scalar values: 11 upholstery variants and 11 drive types.
- The two ID ranges are contiguous and non-overlapping: 9327–9337 and 9338–9348.
- All source/configuration links are checked by the canonical importer.
- The drive-type values are validated against the active controlled enum.
- The existing 682-row equipment availability import and 423 technical observations remain unchanged.
- The import plan is compiled through the trusted manifest builder and is plan-only. It does not apply the importer or write to master data.

## Explicit deferrals

- Bumper lower-cladding, mirror-cap, door-handle and vent-surround colours remain deferred: the existing `exterior_color` attribute means body paint and is not semantically interchangeable with these trim finishes.
- Passenger-seat lumbar adjustment remains deferred because no dedicated active canonical attribute exists; it must not be conflated with driver lumbar adjustment or generic passenger-seat adjustment.
- AFU remains deferred because no exact active canonical attribute has been verified.
- Existing airbag and Rescue Code availability records are already present and are not duplicated.
- Existing passenger-seat height-adjustment availability is already represented with the source's 48 V exclusion.
- Other page-5/page-6 engine, gearbox, fuel, performance, emissions, capacity and mass candidates are retained as crosswalk evidence; existing master observations/ranges are not duplicated.

## Safety

No PDF extraction/rendering, Ollama rerun, candidate regeneration, attribute creation, configuration change, or master-data write is performed by this package. The original source artifact and page-text receipts are hash-bound.

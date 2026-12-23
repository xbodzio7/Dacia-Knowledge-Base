# Striker MY26 — page 4 upholstery variants

**Package ID:** `striker_my26_page4_upholstery_variant_20261224_001`  
**Status:** proposed import plan; no master-data writes  
**Source:** official Polish Striker MY26 cennik, effective 2026-11-02  
**Source code:** `src_pl_striker_price_my26_20261102`  
**Printed page:** 4  
**Canonical attribute:** `upholstery_variant` (existing active string attribute)

## Finding

The retained, provenance-verified page-4 render contains one explicit `Tapicerka` row with four grade columns. Three fragmented Ollama candidates were reconciled to that row by inspecting the existing render and matching the exact retained page text. The grade-to-configuration mapping is explicit in the existing 11-configuration registry:

| Grade | Canonical value | Configurations |
|---|---|---:|
| Essential | specjalna czarna tapicerka materiałowa | 1 |
| Expression | specjalna czarno szara tapicerka materiałowa | 4 |
| Extreme | specjalna tapicerka z czarno‑niebieskiego tworzywa MicroCloud | 3 |
| Journey | specjalna tapicerka z czarno‑niebieskiego tworzywa MicroCloud | 3 |
| **Total** | | **11** |

The grade suffix (e.g. `w wersji expression`) is retained in each row's `source_text` and provenance notes, but not duplicated in the canonical upholstery value.

## Duplicate and scope checks

- The active `upholstery_variant` attribute already exists; no new attribute is created.
- No `upholstery_variant` observation exists for any of the 11 Striker configurations in the current master snapshot.
- The package proposes exactly 11 scalar values, one per configuration, dated 2026-11-02.
- The existing 682-row equipment availability import remains unchanged.
- The import plan is compiled through the trusted manifest builder and is plan-only. It does not apply the importer or write to master data.

## Explicit deferrals

- Bumper lower-cladding, mirror-cap, door-handle and vent-surround colours remain deferred: the existing `exterior_color` attribute means body paint and is not semantically interchangeable with these trim finishes.
- Passenger-seat lumbar adjustment remains deferred because no dedicated active canonical attribute exists; it must not be conflated with driver lumbar adjustment or generic passenger-seat adjustment.
- AFU remains deferred because no exact active canonical attribute has been verified.
- Existing airbag and Rescue Code availability records are already present and are not duplicated.
- Existing passenger-seat height-adjustment availability is already represented with the source's 48 V exclusion.

## Safety

No PDF extraction/rendering, Ollama rerun, candidate regeneration, attribute creation, configuration change, or master-data write is performed by this package. The original source artifact and page-text receipt are independently hash-verified.

# Striker MY26 — page-6 fuel-type import plan

**Package ID:** `striker_my26_page6_fuel_type_20261225_001`  
**Status:** plan-only; no master-data writes  
**Source:** official Polish Striker MY26 cennik, effective 2026-11-02  
**Source code:** `src_pl_striker_price_my26_20261102`

## Scope

Exactly five missing `fuel_type` scalar observations for the five mild hybrid-G 140 configurations. The printed page-6 row **Rodzaj paliwa** states **Benzyna + LPG**; this maps directly to the existing active canonical enum `lpg_petrol`.

| Configuration | Transmission | Source value | Canonical value |
|---|---|---|---|
| `striker_essential_mildhybridg140_4x2_manual` | manual | Benzyna + LPG | `lpg_petrol` |
| `striker_expression_mildhybridg140_4x2_manual` | manual | Benzyna + LPG | `lpg_petrol` |
| `striker_expression_mildhybridg140_4x2_automatic` | automatic | Benzyna + LPG | `lpg_petrol` |
| `striker_extreme_mildhybridg140_4x2_automatic` | automatic | Benzyna + LPG | `lpg_petrol` |
| `striker_journey_mildhybridg140_4x2_automatic` | automatic | Benzyna + LPG | `lpg_petrol` |
| **Total** | | | **5** |

## Integrity checks against main before package creation

- Main base: `32dc7dfbaf48fd461702675cc8911ec6f9d01b0d`.
- Active canonical attribute `fuel_type` exists and is enum-valued.
- Active enum `lpg_petrol` exists in `data/master/enums/fuel_types.csv`.
- All five configurations are active and have active source-configuration links to `src_pl_striker_price_my26_20261102`.
- No existing `fuel_type` natural-key rows exist for these five configurations.
- Master scalar table contained 9,313 rows; maximum ID was 9,348. Proposed IDs are 9,349–9,353 and must be revalidated at any later protected apply.
- The page-6 text/render, source archive digest, canonical provenance receipt and manual page-6 crosswalk are reused. No PDF extraction, rendering, candidate generation or Ollama rerun.

## Explicit exclusions

The six Hybrid 150/155 configurations with source description **Benzyna + elektryczny** are excluded. Do not normalize these to `hybrid`, `mhev`, or any other enum without a separately approved exact mapping. No other attributes or data are in scope.

## Import contract and safety

- One trusted `configuration_values` operation; natural key is configuration + attribute + source.
- Attribute: `fuel_type`; observation date: 2026-11-02; source page: 6.
- Exactly five rows, all source-linked to the registered Striker cennik.
- The deterministic AE manifest builder generates the import manifest during plan-only PR staging; it is not hand-authored.
- This package does not execute an importer or write to master CSVs. Protected write-back requires separate explicit owner approval for the exact manifest SHA-256 after staging passes.

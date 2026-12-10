# Stepway page 20 — folded-mirror width semantic resolution

**Status:** resolved  
**Package:** `sandero_stepway_full_brochure_source_to_master_reconciliation_20261126_001`  
**Finding:** `DIM-004`

## Evidence

- Primary numeric source: official Sandero Stepway brochure dated 2026-02-02, page 20; the diagram contains **1853 mm**.
- Semantic cross-check: official Dacia Stepway technical comparison captured 2026-12-10 explicitly labels **1853/2012 mm** as mirrors **folded/unfolded**.
- Existing master values retained: `overall_width=1784 mm` (excluding mirrors) and `overall_width_with_mirrors=2012 mm` (mirrors unfolded).

## Imported observations

| Configuration | Folded-mirror width |
|---|---:|
| `sandero_stepway_iii_essential_ecog120_manual` | 1853 mm |
| `sandero_stepway_iii_expression_ecog120_manual` | 1853 mm |
| `sandero_stepway_iii_expression_ecog120_automatic` | 1853 mm |
| `sandero_stepway_iii_extreme_ecog120_manual` | 1853 mm |
| `sandero_stepway_iii_extreme_ecog120_automatic` | 1853 mm |

Attribute: `overall_width_with_mirrors_folded` (integer, mm).  
Existing attribute `overall_width_with_mirrors` is clarified as the unfolded-mirror width.

## Boundaries

No existing 2012 mm value was overwritten. No value was projected to non-Stepway Sandero, other models, or configurations outside the five exact brochure-linked Eco-G 120 configurations. The web page is semantic corroboration only; the numeric value is sourced from the archived brochure.

# Change-impact matrix — Sandero Stepway current centre-console evidence (2027-01-02)

## Scope

Resolve only the existing centre_console_variant technical gaps for:
- sandero_stepway_iii_expression_ecog120_automatic
- sandero_stepway_iii_extreme_ecog120_automatic

Both values are directly stated in the standard-equipment section of separate, exact-configuration Dacia Shop pages observed on 2027-01-02.

## Evidence and write-back

| Configuration | Official Dacia Shop source | Exact standard-equipment text | Canonical value |
|---|---|---|---|
| Stepway Expression Eco-G 120 automatic | src_pl_dacia_shop_sandero_stepway_expression_ecog120_auto_20270102 | środkowa konsola ze schowkiem i podłokietnikiem | storage with armrest |
| Stepway Extreme Eco-G 120 automatic | src_pl_dacia_shop_sandero_stepway_extreme_ecog120_auto_20270102 | środkowa konsola ze schowkiem i podłokietnikiem | storage with armrest |

- Existing attribute centre_console_variant is reused; no schema or attribute change.
- Existing shared completeness scope is retained; no scope is removed or expanded.
- Two exact configuration values and two source registrations/mappings are added.
- No source extraction, PDF processing, or historical observation overwrite.

## Explicit non-inferences

- Do not transfer either value to manual Stepway, non-Stepway Sandero, another grade or powertrain.
- Keyless Entry does not establish key_count; no key-count value is added.
- Vehicle-specific selected option packages are not generalized.
- Absence of other equipment entries from the page is not treated as not_available.

## Expected report effect

After canonical regeneration, the two exact configuration rows should each lose one missing technical slot. No equipment gap, manual configuration, source-gap review classification or unrelated technical slot should change.

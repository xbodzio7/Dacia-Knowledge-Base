# Sandero Stepway Eco-G 120 automatic — current official web evidence (2027-01-02)

## Observation scope

Observed on **2027-01-02** on official Dacia Poland Dacia Shop vehicle-detail pages. Each page identifies an exact Sandero Stepway grade and Eco-G 120 automatic transmission. The evidence below is limited to the exact configuration named in each section. Dealer-selected options are not generalized.

## Expression — exact Dacia Shop detail

- Configuration: **Sandero F2 Stepway Expression Eco-G 120 auto**, petrol/LPG, automatic.
- URL: https://www.dacia.pl/katalog-nci/szczegoly.html?productId=VEH_UU1DJF00278071146
- The page heading identifies “SANDERO F2 expression stepway Eco-G 120 auto”; the drivetrain line states “benzyna/gaz - automatyczna”.
- Under “KOMFORT I WNĘTRZE — wyposażenie standardowe”, the page explicitly lists:
  - “środkowa konsola ze schowkiem i podłokietnikiem”.
- Exact quotation maps to the existing canonical centre_console_variant value storage with armrest.
- The page also lists vehicle-specific selected options; none are used as grade-wide evidence.

## Extreme — exact Dacia Shop detail

- Configuration: **Sandero F2 Stepway Extreme Eco-G 120 auto**, petrol/LPG, automatic.
- URL: https://www.dacia.pl/katalog-nci/szczegoly.html?productId=VEH_UU1DJF00X78069726
- The page heading identifies “SANDERO F2 extreme stepway Eco-G 120 auto”; the drivetrain line states “benzyna/gaz - automatyczna”.
- Under “KOMFORT I WNĘTRZE — wyposażenie standardowe”, the page explicitly lists:
  - “środkowa konsola ze schowkiem i podłokietnikiem”.
- Exact quotation maps to the existing canonical centre_console_variant value storage with armrest.
- The page also lists vehicle-specific selected options (including option packages); none are used as grade-wide evidence.

## Master-data write-back

| Configuration | Attribute | Canonical value | Source |
|---|---|---|---|
| Sandero Stepway Expression Eco-G 120 automatic | centre_console_variant | storage with armrest | src_pl_dacia_shop_sandero_stepway_expression_ecog120_auto_20270102 |
| Sandero Stepway Extreme Eco-G 120 automatic | centre_console_variant | storage with armrest | src_pl_dacia_shop_sandero_stepway_extreme_ecog120_auto_20270102 |

No new attribute or completeness slot is introduced. The existing shared configuration_completeness.json scope already declares centre_console_variant for both exact configurations; the two current observations close those two missing technical slots.

## Preserved boundaries

- No values are transferred to Sandero (non-Stepway), manual transmissions, other grades or other powertrains.
- The Extreme page's Keyless Entry wording does not establish the number of supplied keys; key_count remains unresolved wherever it is still missing.
- No equipment availability is inferred from absence in either page.
- No historical observation is overwritten; both values are dated current web observations.

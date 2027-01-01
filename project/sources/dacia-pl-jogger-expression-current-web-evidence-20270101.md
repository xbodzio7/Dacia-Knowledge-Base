# Jogger Expression Eco-G 120 manual — current web evidence (2027-01-01)

## Observation date and scope

Observed on **2027-01-01** from official Dacia Poland web pages. This capture is limited to the exact Expression Eco-G 120 manual configurations below. It does not authorize transferring a value to Extreme, Essential, automatic, Hybrid 155, or another seat count.

## Five-seat configuration — official Dacia Shop detail

- Configuration: **Jogger F.2 Expression Eco-G 120, 5 seats, petrol/LPG, manual**.
- URL: https://www.dacia.pl/katalog-nci/szczegoly.html?productId=VEH_UU1DJF00677815417
- The page identifies the vehicle as “JOGGER F.2 expression Eco-G 120 5-miejsc”, “benzyna/gaz - manualna”.
- Under “KOMFORT I WNĘTRZE — wyposażenie standardowe”, the page explicitly lists:
  - “środkowa konsola ze schowkiem i podłokietnikiem”;
  - “kierownica pokryta skórą ekologiczną”.
- The page is a Dacia Shop vehicle-detail page. Only the two items explicitly presented in the standard-equipment list are used; dealer-selected options are not generalized.

## Seven-seat configuration — live configurator

- Configuration: **Jogger (7 miejsc) Expression Eco-G 120, 7 seats, LPG, manual**.
- URL: https://www.dacia.pl/samochody/jogger-ri1-ph2-7seats/konfigurator.html
- The page heading and selected configuration identify “JOGGER (7 MIEJSC) expression Eco-G 120 7-miejsc”; the selected engine is Eco-G 120 with manual transmission.
- Under the current standard-equipment section, the page explicitly lists:
  - “środkowa konsola ze schowkiem i podłokietnikiem”;
  - “kierownica pokryta skórą ekologiczną”.
- This is an exact current configurator observation, not a saved 2026 PDF snapshot.

## Master-data write-back

The two exact source quotations map to existing canonical values:

| Configuration | Attribute | Canonical value | Source |
|---|---|---|---|
| Jogger Expression Eco-G 120 manual, 5 seats | `centre_console_variant` | `storage with armrest` | `src_pl_dacia_shop_jogger_expression_5seat_ecog120_manual_20270101` |
| Jogger Expression Eco-G 120 manual, 5 seats | `steering_wheel_material` | `eco_leather` | `src_pl_dacia_shop_jogger_expression_5seat_ecog120_manual_20270101` |
| Jogger Expression Eco-G 120 manual, 7 seats | `centre_console_variant` | `storage with armrest` | `src_pl_dacia_configurator_jogger_expression_7seat_ecog120_manual_20270101` |
| Jogger Expression Eco-G 120 manual, 7 seats | `steering_wheel_material` | `eco_leather` | `src_pl_dacia_configurator_jogger_expression_7seat_ecog120_manual_20270101` |

The 10-inch Media Display value for both Expression manual seat counts was already present from the exact 2026-08-09 configurator PDF evidence; no duplicate value was created.

## Remaining boundaries

- Jogger Essential 5-seat `infotainment_screen_size` remains unresolved. Expression's 10-inch Media Display is not transferred to Essential.
- Jogger Extreme 5/7-seat and Hybrid 155 Extreme 5/7-seat `key_count` remain unresolved. Keyless Entry, or a key with three buttons, does not establish how many keys are supplied.
- No values were transferred across seat counts, grades, engines, fuel types or transmissions.

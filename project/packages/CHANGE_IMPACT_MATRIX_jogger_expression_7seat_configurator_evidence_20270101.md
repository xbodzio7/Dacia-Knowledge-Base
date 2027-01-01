# Change-impact matrix — Jogger Expression 7-seat configurator evidence (2027-01-01)

## Scope

Register one live Polish Dacia configurator source and two source-confirmed facts for the exact configuration `jogger_expression_7seat_ecog120_automatic`.

Source: `src_pl_dacia_configurator_jogger_expression_7seat_ecog120_automatic_20270101` (Dacia Poland live configurator; 2027-01-01).

## Changed canonical paths

- `data/master/sources.csv` — one source registry entry.
- `data/master/source_configurations.csv` — one `documents` relation to the exact seven-seat Expression Eco-G 120 automatic configuration.
- `data/master/configuration_attribute_availability.csv` — `automatic_door_locking=standard`, quote: “automatyczne zamykanie drzwi po ruszeniu”.
- `data/master/configuration_attribute_values.csv` — `particulate_filter=true`, quote: “filtr cząstek stałych”.

## Impact and safeguards

- No values are projected to another trim, seat count, engine, fuel or gearbox.
- Existing evidence rows for this configuration are reused; no duplicate observations are intended.
- The particulate-filter row uses unique ID `9354`; the previous draft duplicate ID `9225` was corrected before merge.
- Silence in the configurator modal is not interpreted as `not_available`; three unconfirmed candidates remain unchanged.
- No PDF extraction, page rendering, analytical report generation, importer-spec creation or unrelated infrastructure change is in scope.
- Required validation: CSV/data preflight, importer and master/spec integrity tests, project-state transition, generated documentation baseline, Python 3.10/3.13/3.14 and Windows package checks.

## Expected downstream impact

- Canonical master-data counts and the generated state summary change by one availability row and one scalar value.
- README, CHANGELOG and SESSION_STATE generated baseline blocks must match canonical state.
- Comparator source data can expose the two facts for the exact configuration after the normal publication workflow.

# Striker MY26 technical data review — 2026-11-24

Report ID: striker_my26_technical_data_review_20261124_001
Generated: 2026-12-19T14:00:00+01:00
Analysed commit: 2bbaccb7f961bdca53646bc14c54bdedc719b89d
Status: current
Scope: Official Polish Striker MY26 cennik effective 2026-11-02; technical and performance evidence from pages 6–7 across 11 exact source-linked configurations. 453 scalar observations and 21 bounded ranges are imported, including eight standing-kilometre, eleven minimum running-order mass and eleven maximum folded-seat cargo-volume observations. Remaining source semantics stay excluded.

## Scope and source

- Official Polish Striker MY26 cennik effective 2026-11-02
- Source: `src_pl_striker_price_my26_20261102`; archived file: `PDF/Cenniki/striker-price.pdf`
- SHA-256: `d9e1e874ceaf2b65faf37650ad7be4b9a7c9710ee1d09cbdee5856c286e62d35`
- Eight pages; pages 6 and 7 reviewed; 11 exact source-linked configurations

## Imported data

- **453 scalar observations** across 45 declarative import specifications
- **21 bounded-range observations** across 3 range specifications
- Observation date: 2026-11-02

### Technical data

The source identifies three 1,199 cm³ three-cylinder powertrain columns (12 valves) and one 1,789 cm³ four-cylinder hybrid 155 column (16 valves). The first three are 48 V mild-hybrid systems; hybrid 155 is a 280 V full hybrid. Source-stated engine outputs, torque, traction-motor output, HSG output, battery capacity, emission standard, particulate-filter presence and transmission descriptions are stored without calculating unprinted totals.

The hybrid 150 row prints engine output plus a 10 kW traction motor; no combined system total is calculated. Hybrid 155's 116 kW system output is stored because it is explicitly printed.

### Performance, fuel and capacity

Petrol/LPG distinctions are preserved for mild hybrid-G 140 acceleration, tank capacity, CO₂ and combined fuel consumption. Printed intervals are stored as bounded ranges, not flattened. Hybrid 155 CO₂ notation `95/96` remains unresolved.

Minimum luggage volume is imported using `boot_capacity`. Maximum folded-seat volume is separately imported as `maximum_cargo_volume_rear_seats_folded`, preserving its rear-seats-folded measurement basis.

### Dimensions

The page-7 vector diagram was visually inspected because its measurements are not embedded in the PDF text layer. Imported dimensions include overall length, widths with and without mirrors, overall height, height with tailgate open, wheelbase, front/rear track, overhangs and ground clearance. 4x2/4x4 differences are assigned only to matching configurations.

## Explicit exclusions

- Hybrid 155 CO₂ `95/96`: no unsupported range or trim mapping.
- Minimum mass in running order without options: imported as `minimum_mass_running_order_without_options`, distinct from kerb weight.
- Tyre-size list: no trim-level standard/optional fitment crosswalk; only summer tyre season is recorded.
- 1000 m standing-start time: 32 s is imported for mild hybrid-G 140 manual/automatic and hybrid 150 4x4; Hybrid 155 is explicitly `NC` and remains without a numeric value.
- Interior/seat diagram measurements with unexplained asterisks and unlabeled endpoints remain unresolved.

## Non-changes

No prices, priced options, package memberships, commercial-item mappings, model/version/configuration records or equipment availability records are changed. No brochures or configurator observations are used.

## Source verification

The archived PDF identity is fixed by its registered SHA-256, byte size and eight-page count. Page-6 transcription was checked against the extracted text in source-audit artifact 14963738199 from workflow run 45487054378. The general Quality runner verifies the same PDF binary identity but does not attempt text extraction because its pinned PDF text backend is not installed there. Page-7 dimensions were visually transcribed from the vector diagram; text matching is skipped only for that page while binary identity remains verified.

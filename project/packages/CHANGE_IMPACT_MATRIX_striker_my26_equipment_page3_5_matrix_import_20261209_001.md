# Change impact matrix — Striker MY26 equipment matrix pages 3–5

Package: `striker_my26_equipment_page3_5_matrix_import_20261209_001`

## Direct changes
- Append 682 dated equipment-availability observations to `data/master/configuration_attribute_availability.csv`.
- Add a 682-cell evidence specification for 11 exact Striker configurations and 62 existing boolean attributes.
- Add a deterministic source-hash/configuration/attribute/status importer and regression tests.
- Add a package report recording exact source pages, status semantics and exclusions.

## Downstream impact
- Configuration completeness and equipment comparison outputs for Striker now have 62 source-backed equipment attributes.
- Existing catalogue-price, 423 technical scalar and 21 range observations are unchanged.
- Existing 121 commercial-item mappings and the D-035 package marker interpretation are unchanged.
- No model/version/configuration records, attributes, source records or branch protection settings change.

## Evidence and safeguards
- Archived source SHA-256 is fixed to `d9e1e874ceaf2b65faf37650ad7be4b9a7c9710ee1d09cbdee5856c286e62d35`.
- HDC is limited to exact 4x4 configurations where the source says so.
- Passenger-seat height adjustment excludes 48 V configurations.
- Named package components remain `package`, not `standard`.
- The undefined `P` marker is not imported.
- Importer refuses partial/conflicting source/date rows and checks contiguous IDs.

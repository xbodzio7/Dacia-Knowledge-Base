# Change impact matrix — Sandero Stepway remaining brochure reconciliation

**Package ID:** `sandero_stepway_remaining_brochure_source_to_master_reconciliation_20261208_001`  
**Review date:** 2026-12-08  
**Source:** `src_pl_sandero_stepway_brochure_20260202`  
**Source SHA-256:** `800e6e6df78e55e9fd3ac270dd5df26447c82830c92ced112ee83c3b44595d48`

## Scope

- Visually review remaining brochure pages 1–16 and 21 using the recovered 21-page rendered artifact.
- Reuse the already reviewed page-17–20 receipts; do not repeat those reviews or the 414-candidate inventory.
- Reconcile candidate claims with the current master and exact source/configuration links.
- Apply only direct, unsuperseded scalar observations.

## Master-data changes

Fourteen append-only scalar rows, IDs 9000–9013, for the five exact Eco-G 120 configurations linked to the brochure:

| Attribute | Source page | Values | Configurations |
|---|---:|---|---:|
| `youclip_mount_points` | 8 | 3 standard points; two accessory points excluded | 5 |
| `usb_ports_count` | 13 | 1 | Essential |
| `speaker_count` | 14 | 4 | Expression |
| `usb_ports_count` | 14 | 3 | Expression |
| `speaker_count` | 15 | 4, inherited through Expression+ | Extreme |
| `usb_ports_count` | 15 | 3, inherited through Expression+ | Extreme |

Essential's two-speaker value already existed and was not duplicated. The six-speaker Media Nav Live system is optional and is not stored as the base configuration's speaker count.

Six declarative specs were added under `data/imports/configuration_values/`; `tests/test_configuration_value_import_specs.py` now registers them. The canonical importer contract and source-file verification remain in force.

## Explicit non-changes / deferrals

- No projection to TCe 110 or Hybrid 155; the raw brochure's source/configuration registry link currently covers five Eco-G 120 configurations.
- No colour-name normalization, colour availability expansion or price-surcharge inference from page 12.
- No accessory compatibility or configuration mapping from page 16.
- No roof-rail overwrite; page-13/page-18 conflict remains open.
- No Media Nav Live standard-fitment or six-speaker base-configuration import; page-15/page-19 conflict remains open.
- No 1853 mm dimension import; mirror-state semantics remain `DIM-004: needs_review`.
- No changes to branch protection, required checks, workflows or release settings.

## Validation

The PR must pass all six required checks on its exact final head SHA. Merge only after a fresh current-base, zero-behind, clean-mergeability check and the expected-head SHA guard.

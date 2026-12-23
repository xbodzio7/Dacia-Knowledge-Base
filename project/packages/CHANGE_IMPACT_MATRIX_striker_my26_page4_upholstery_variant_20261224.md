# Change-impact matrix — Striker MY26 residual page 4 and page 6 values

## Inventory

| Entity | Added | Changed | Removed | Impact |
|---|---:|---:|---:|---|
| Proposed scalar observations | 22 | 0 | 0 | 11 upholstery variants + 11 drive types |
| Canonical attributes | 0 | 0 | 0 | Reuses active `upholstery_variant` and `drive_type` |
| Controlled enum values | 0 | 0 | 0 | Reuses active `4x2` and `4x4` values |
| Configurations / source links | 0 | 0 | 0 | All 11 existing source-linked configurations reused |
| Master data | 0 | 0 | 0 | Plan-only; no apply |
| Import specifications | 2 | 0 | 0 | Package-scoped declarative JSON specs |
| Import operations | 2 | 0 | 0 | Separate page-4 and page-6 trusted operations |

## Evidence and validation

- Source SHA-256: `d9e1e874ceaf2b65faf37650ad7be4b9a7c9710ee1d09cbdee5856c286e62d35`.
- Origin artifact #14963738199 SHA-256 (canonical GitHub receipt): `058dd3f3708ab4f887d4f0d0997837dae3952fbc6e093db147482fb448b09a5c`.
- Canonical provenance receipt SHA-256: `da4a63f7c6a7d309bb78fc828825df508c3132d401bc065e9434a473d639cdc6`.
- Page-4 text SHA-256: `76543ad7434105bd654ffd58e76bbd7316d3e40a633fb683ae8cb614dfae3e8c` (12,082 bytes).
- Page-6 text SHA-256: `50993f2e10e3b6d7306d3f2afeaca13b1eb5fb27a16667ce05349ec6e42d3be9` (6,050 bytes).
- Existing retained page renders were inspected; their local byte hashes are recorded in the page evidence receipts.
- Existing master snapshot has no Striker `upholstery_variant` or `drive_type` rows; the proposed 22 natural keys are missing, not conflicting.
- `drive_type` is an active enum with the exact source-faithful values `4x2` and `4x4`; the source label alias is verified.
- The package test uses the canonical importer parser and read-only `plan_import`; it does not re-extract or re-render the PDF.

## Impact review

| Area | Result | Notes |
|---|---|---|
| Source identity / provenance | PASS | Source and page artifact receipts are hash-bound |
| Upholstery semantics | PASS | Existing `upholstery_variant` contract and prior cennik usage are reused |
| Drive-type semantics | PASS | Verified source alias maps to active enum; 4x2 does not imply axle |
| Configuration assignment | PASS | Four printed powertrain columns map to 11 registered configurations |
| Duplicate detection | PASS | Zero existing Striker values for either proposed attribute |
| Other page-4 candidates | Deferred | Colour descriptors, passenger lumbar and AFU are not forced into unrelated attributes |
| Other page-5/page-6 candidates | Covered/deferred | Existing technical values/ranges and configuration metadata are retained; no duplicate imports |
| Master data | N/A | Proposed plan only; zero writes |
| CI | Pending | All six required checks remain mandatory on the exact final PR head |

## Closure

No import is applied by this package. A successful staging result proves only that the proposed import plan is valid; the two operations contain 22 missing target rows in total. Master data remains unchanged until the separate protected approval/apply/write-back gate is explicitly exercised.

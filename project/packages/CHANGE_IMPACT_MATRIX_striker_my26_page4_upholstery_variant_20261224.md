# Change-impact matrix — Striker MY26 page-4 upholstery variant

## Inventory

| Entity | Added | Changed | Removed | Impact |
|---|---:|---:|---:|---|
| Proposed scalar observations | 11 | 0 | 0 | One exact upholstery value per existing Striker configuration |
| Canonical attributes | 0 | 0 | 0 | Reuses active `upholstery_variant` |
| Configurations / source links | 0 | 0 | 0 | All 11 existing source-linked configurations reused |
| Master data | 0 | 0 | 0 | Plan-only; no apply |
| Import specifications | 1 | 0 | 0 | Package-scoped declarative JSON spec |
| Import manifests | 0 | 0 | 0 | Generated/validated by the trusted manifest builder during staging |

## Evidence and validation

- Source SHA-256: `d9e1e874ceaf2b65faf37650ad7be4b9a7c9710ee1d09cbdee5856c286e62d35`.
- Origin artifact #14963738199 SHA-256: `058dd3f3708ab4f887f4d0f0997837dae3952fbc6e093db147482fb448b09a5c`.
- Canonical provenance receipt SHA-256: `da4a63f7c6a7d309bb78fc828825df508c3132d401bc065e9434a473d639cdc6`.
- Page-4 text SHA-256: `76543ad7434105bd654ffd58e76bbd7316d3e40a633fb683ae8cb614dfae3e8c` (12,082 bytes).
- Existing retained page render SHA-256: `b8ffae678388a1385dc861afed60ddb51dd892f62b372e1f5a47c9d2c8c75ce8` (298,445 bytes).
- Existing master snapshot has no Striker `upholstery_variant` rows; the proposed 11 natural keys are missing, not conflicting.
- Exact source configuration relationships and active attribute contract are validated by the canonical importer.
- The package test uses the canonical importer parser and read-only `plan_import`; it does not re-extract or re-render the PDF.

## Impact review

| Area | Result | Notes |
|---|---|---|
| Source identity / provenance | PASS | Source and page artifact receipts are hash-bound |
| Attribute semantics | PASS | Existing `upholstery_variant` contract and prior cennik usage are reused |
| Configuration assignment | PASS | Exact grade headings map to the 11 registered Striker configurations |
| Duplicate detection | PASS | Zero existing Striker values for this attribute/configuration scope |
| Other page-4 candidates | Deferred | Colour descriptors, passenger lumbar and AFU are not forced into unrelated attributes |
| Portfolio / comparison scope | N/A | No scope definitions or generated counts changed |
| Master data | N/A | Proposed plan only; zero writes |
| CI | Pending | All six required checks remain mandatory on the exact final PR head |

## Closure

No import is applied by this package. A successful staging result proves only that the proposed import plan is valid and has 11 missing target rows; master data remains unchanged until the separate protected approval/apply/write-back gate is explicitly exercised.

# Change-impact matrix — Striker MY26 page-4 upholstery and page-6 crosswalk

## Current package inventory

| Entity | Added | Changed | Removed | Impact |
|---|---:|---:|---:|---|
| Proposed scalar observations in current plan | 11 | 0 | 0 | Page-4 upholstery variants |
| Canonical attributes | 0 | 0 | 0 | Reuses active `upholstery_variant` |
| Configurations / source links | 0 | 0 | 0 | 11 existing source-linked configurations reused |
| Master data | 0 | 0 | 0 | Plan-only; no apply |
| Import specifications | 1 | 0 | 0 | One package-scoped declarative JSON spec |
| Import operations | 1 | 0 | 0 | One page-4 operation; avoids same-table ID allocation conflicts |

## Retained next-step crosswalk (not part of current import plan)

| Attribute | Candidate missing values | Canonical mapping | Next action |
|---|---:|---|---|
| `drive_type` | 11 | Verified source alias; active enum `4x2` / `4x4` | Separate package after upholstery apply; IDs 9338–9348 |
| `fuel_type` | 5 | Verified source alias; exact `benzyna + LPG` → `lpg_petrol` mapping | Separate package after drive-type apply; IDs 9349–9353 |
| Hybrid 150/155 fuel descriptions | 6 | `benzyna + elektryczny` not covered by established exact mapping | Defer semantic normalization |

The page-6 source render, page-text hashes, candidate IDs and manual crosswalk are retained in the evidence receipts. These 16 proposed page-6 values are not in the current plan because each same-table import operation must be planned against the updated master after the previous operation has been applied.

## Evidence and validation

- Source SHA-256: `d9e1e874ceaf2b65faf37650ad7be4b9a7c9710ee1d09cbdee5856c286e62d35`.
- Origin artifact #14963738199 SHA-256 (canonical GitHub receipt): `058dd3f3708ab4f887d4f0d0997837dae3952fbc6e093db147482fb448b09a5c`.
- Canonical provenance receipt SHA-256: `da4a63f7c6a7d309bb78fc828825df508c3132d401bc065e9434a473d639cdc6`.
- Page-4 text SHA-256: `76543ad7434105bd654ffd58e76bbd7316d3e40a633fb683ae8cb614dfae3e8c` (12,082 bytes).
- Page-6 text SHA-256: `50993f2e10e3b6d7306d3f2afeaca13b1eb5fb27a16667ce05349ec6e42d3be9` (6,050 bytes).
- Existing retained page renders were inspected; their local byte hashes are recorded in the page evidence receipts.
- No Striker `upholstery_variant` observation exists in the current master; all 11 natural keys are missing, not conflicting.
- The page-4 package test uses the canonical importer parser and read-only `plan_import`; it does not re-extract or re-render the PDF.

## Impact review

| Area | Result | Notes |
|---|---|---|
| Source identity / provenance | PASS | Source and page artifact receipts are hash-bound |
| Upholstery semantics | PASS | Existing active canonical attribute reused |
| Page-6 drivetrain semantics | Reviewed; sequential | Verified source alias and enum; separate operation after current apply |
| Page-6 LPG/petrol semantics | Reviewed; sequential | Exact established mapping; separate operation after drive-type apply |
| Duplicate detection | PASS for current operation | Zero existing Striker upholstery values |
| Other page-4 candidates | Deferred | Colour descriptors, passenger lumbar and AFU not forced into unrelated attributes |
| Other page-5/page-6 candidates | Covered/deferred | Existing technical values/ranges and configuration metadata are retained; no duplicate imports |
| Master data | N/A | Current plan only; zero writes |
| CI | Pending | All six required checks remain mandatory on exact final PR head |

## Closure

The current package contains one plan-only operation and 11 missing target rows. The page-6 crosswalk is preserved for subsequent sequential packages after the current apply is verified. Master data remains unchanged until the separate protected approval/apply/write-back gate is explicitly exercised.

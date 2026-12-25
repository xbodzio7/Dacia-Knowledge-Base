# Striker MY26 — page-6 drive-type import plan

**Package ID:** `striker_my26_page6_drive_type_20261225_001`  
**Status:** plan-only; no master-data writes  
**Source:** official Polish Striker MY26 cennik, effective 2026-11-02  
**Source code:** `src_pl_striker_price_my26_20261102`

## Scope

This package prepares exactly 11 missing `drive_type` scalar observations from the printed page-6 row **Rodzaj napędu**. The source and page-level review are reused from the provenance-verified artifact; PDF extraction, rendering, candidate generation and semantic analysis are not repeated.

| Source powertrain column | Printed value | Canonical enum | Configurations |
|---|---:|---|---:|
| mild hybrid-G 140 manual | 4X2 | `4x2` | 2 |
| mild hybrid-G 140 automatic | 4X2 | `4x2` | 3 |
| hybrid 150 4x4 automatic | 4X4 | `4x4` | 3 |
| hybrid 155 automatic | 4X2 | `4x2` | 3 |
| **Total** | | | **11** |

The source label is a verified alias for the active canonical attribute `drive_type`. The enum registry explicitly defines neutral `4x2` and `4x4` values. In particular, `4x2` is used as printed; no front-wheel-drive inference (`fwd`) is made.

## Integrity checks performed against current main

- Current main after PR #1259: `0f218dd2a689b7a236ac645037312dfc1e5fb30b`.
- Current scalar master: 9,302 rows, maximum ID 9,337.
- No Striker `drive_type` observations exist.
- All 11 target configurations are active and each has an active source-configuration link to `src_pl_striker_price_my26_20261102`.
- Existing active attribute `drive_type` is enum-valued; the active enum domain is `data/master/enums/drive_types.csv`.
- Canonical enum values `4x2` and `4x4` are active.
- Next scalar IDs are 9,338–9,348. This is a proposed allocation only and must be revalidated against main immediately before any later protected apply.

## Import contract

- One trusted `configuration_values` operation.
- Attribute: `drive_type`; observation date: 2026-11-02; source page: 6.
- Natural key: configuration + attribute + source.
- Exactly 11 rows, all source-linked to the registered Striker cennik.
- The package's `import-plan.json` is compiled by the repository's deterministic AE manifest builder during PR staging. The generated manifest is not hand-authored.

## Safety boundary

This PR is limited to source-backed plan preparation and validation. It does **not** execute an importer, write to master CSVs, or authorize a protected write-back. Any apply requires a separate explicit owner approval for the exact manifest SHA-256 after plan-only staging has passed. The later `fuel_type` package remains separate and sequential; the six Hybrid 150/155 fuel descriptions remain deferred under the existing exact-mapping rule.

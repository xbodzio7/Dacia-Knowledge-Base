# Sandero hatchback brochure residual gap closure — YouClip and Media Display

Report ID: sandero_brochure_gap_closure_20261212_001
Generated: 2026-12-12T22:50:01.713Z
Analysed commit: fcd61a73cd0290d8b1ce8eebb5c7f4762b302f12
Status: current
Scope: Twelve source-backed scalar observations for YouClip and standard Media Display across four source-linked Sandero hatchback Eco-G 120 Expression/Journey configurations.

## Result

- 12 new configuration-value observations: 4 YouClip counts, 4 speaker counts and 4 Media Display front USB-C counts.
- Five declarative import specifications added.
- No new source/configuration links or availability records.
- Four exact Sandero hatchback configurations only; no Stepway transfer.
- The package is in progress until exact-head technical validation and PR-bound state closeout.

## Evidence and page mapping

| Fact | PDF physical page | Printed page | Source excerpt | Result |
|---|---:|---:|---|---:|
| Standard YouClip mounts | 8 | 7 | do trzech zaczepów standardowo | 3 |
| Expression Media Display speakers | 14 | 13 | 4 głośnikami | 4 |
| Expression Media Display front USB-C | 14 | 13 | 3 gniazdami USB-C | 3 |
| Journey inheritance | 15 | 14 | journey = expression + | Expression standard values inherited |

The archived candidate ledger records the exact candidate IDs for every accepted observation. The printed page number and physical PDF page index are retained separately. The importer's `source_page` field uses the physical PDF page index.

## Configuration coverage

| Configuration | YouClip points | Standard Media Display speakers | Front USB-C ports |
|---|---:|---:|---:|
| Sandero Expression Eco-G 120 manual | 3 | 4 | 3 |
| Sandero Expression Eco-G 120 automatic | 3 | 4 | 3 |
| Sandero Journey Eco-G 120 manual | 3 | 4 | 3 |
| Sandero Journey Eco-G 120 automatic | 3 | 4 | 3 |

## Preserved boundaries

- Two additional YouClip points behind the rear headrests are accessories, not standard mounting points.
- Media Nav Live with six speakers remains optional; it is not the standard Media Display configuration.
- `usb_ports_count=3` retains the established front Media Display port count. Rear USB-C remains represented by the existing separate `rear_usb_c_ports` availability record; no rear USB-C availability row was duplicated.
- No Stepway evidence, tyre-repair-kit, Journey wheel-finish, centre-console variant or unrelated candidate was imported.
- The brochure remains `partial_review`; this package does not claim full-document assimilation.

## Completeness scope synchronization
- The global source-scoped `configuration_completeness.json` now declares the three slots specifically for `src_pl_sandero_brochure_20260202`, allowing the registered brochure source for both manual hatchback configurations without broadening unrelated source scopes.

- The manual Eco-G 120 completeness scope already declared the three technical slots. Six obsolete `not_stated` decisions for manual Expression/Journey were removed from the active gap-evidence set because the new brochure-backed master rows now satisfy them. The original dated cennik gap-review reports remain the historical record.
- The automatic Eco-G 120 completeness scope now declares `speaker_count`, `usb_ports_count` and `youclip_mount_points` for its two linked Expression/Journey configurations. The automatic gap-evidence file had no decisions for these slots.
- This aligns both manual and automatic comparison scopes with the new master observations and removes the CI mismatch between observed technical slots and expected/missing scope.

## Technical validation

The five import specs and twelve master rows are committed together. Exact-head GitHub Actions validation is pending. No importer execution or test pass is claimed before CI completes.

## Evidence-to-row integrity

Every accepted evidence record contains the source SHA-256, candidate IDs, PDF physical page index, printed page, exact excerpt, configuration, attribute, normalized value, import spec path, import-row code and master record ID. There are 12 accepted evidence records and 12 corresponding import rows, with no unmatched entries.

## Input provenance

The embedded `report_metadata.input_files` records Git blob SHA and SHA-256 for the archived brochure, candidate ledger, prior source/review records, master registries, canonical master tables and all five import specs.


## Freshness deferral — 2026-12-14

**Status: needs_review.** This report predates the completed 21-page Sandero visual coverage audit and the page 8–10 source-to-master reconciliation. Its embedded input provenance for `project/source-audit/sandero-brochure-20260202-audit.md` is stale. The report is intentionally retained as historical evidence, not treated as current; regenerate it from the updated audit before using it for a new portfolio decision. Existing accepted observations and retained page evidence must not be repeated.

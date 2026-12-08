# Sandero Stepway — remaining brochure visual and semantic reconciliation

Report ID: sandero_stepway_remaining_brochure_visual_semantic_reconciliation_20261208
Generated: 2026-12-08T10:19:54.303Z
Analysed commit: f83e06e1b1143658d7f2c213a544b552308af316
Status: needs_review
Scope: Human visual/semantic review of remaining Sandero Stepway brochure pages 1-16 and 21, reuse of prior page 17-20 receipts, current-master reconciliation, and append-only import of 14 exact scalar observations for five source-linked Eco-G 120 configurations.

**Review date:** 2026-12-08  
**Package:** `sandero_stepway_remaining_brochure_source_to_master_reconciliation_20261208_001`  
**Source:** `PDF/Broszury/DACIA SANDERO STEPWAY broszura 20260202.pdf`  
**Source SHA-256:** `800e6e6df78e55e9fd3ac270dd5df26447c82830c92ced112ee83c3b44595d48`

## Evidence reviewed

The recovered GitHub Actions artifact `dkb-pdf-analysis-46523052813` (run #46523052813, artifact ID `15428921092`) contains the 21-page text extraction and all 21 rendered PNG pages. Its SHA-256 is `9d8f90e2f185dcf693b1bbe5e4bc8a98fddb77e88460a7c64ca4085ef1989dc`. The artifact manifest's source SHA-256 matches the currently registered brochure. Pages **1–16 and 21** were visually reviewed in this pass. Existing page-17–20 reviews and receipts were reused; those pages were not reprocessed.

## Imported — 14 scalar observations

Only five Eco-G 120 configurations explicitly linked to the brochure in `data/master/source_configurations.csv` were included. No projection was made to TCe 110 or Hybrid 155.

| Source page | Attribute | Value | Configurations | Reason |
|---:|---|---:|---:|---|
| 8 | `youclip_mount_points` | 3 | 5 | Three points explicitly standard; two additional points are optional accessories |
| 13 | `speaker_count` | 2 | Essential | Two speakers stated; a separate 2026-02-02 observation is retained alongside the later 2026-08-09 configurator observation |
| 13 | `usb_ports_count` | 1 | Essential | One USB-C port stated |
| 14 | `speaker_count` | 4 | Expression | Four speakers in standard Media Display |
| 14 | `usb_ports_count` | 3 | Expression | Three USB-C ports stated |
| 15 | `speaker_count` | 4 | Extreme | Extreme = Expression+; standard Media Display inherited |
| 15 | `usb_ports_count` | 3 | Extreme | Extreme = Expression+ |

The page-13 Essential two-speaker value was also present in a later 2026-08-09 configurator observation. A separate 2026-02-02 brochure observation was added to preserve source chronology. The six-speaker Media Nav Live system is optional; it was not stored as the base configuration's speaker count.

**New master IDs:** 9000–9014. Seven declarative import specifications were added under `data/imports/configuration_values/`; the configuration-value import contract test was extended to register them.

## Confirmed but deferred

- **Page 12 — colours:** seven names and finish/Essential footnotes were visually confirmed, but no mapping to later normalized colours, configuration availability or price surcharges is justified.
- **Pages 13 and 18 — roof rails:** the black modular roof-rail statement conflicts with the separate page-18 matrix rows. No overwrite or inference.
- **Pages 15 and 19 — Media Nav Live:** page 15 describes the six-speaker system as optional; the page-19 matrix conflict remains open. Do not treat six speakers as standard.
- **Page 16 — accessories:** Aero Cargo Box 310 l, roof crossbars and other accessories were reviewed, but current MY26 compatibility and exact configuration fitment are not established.
- **Page 20 — 1853 mm:** mirror-state semantics remain unresolved under `DIM-004`; no import.

The prior 414-candidate disposition and entity-mapping reports remain marked `legacy: true` and are retained as navigation/history aids. This report is the current provenance-bearing visual review; it supersedes only the page-level dispositions explicitly resolved here.


## Downstream comparison-scope updates

The two current Sandero/Stepway Eco-G 120 comparison scopes were extended to declare the newly observed scalar slots `speaker_count`, `usb_ports_count` and `youclip_mount_points`:

- `data/reporting/sandero_ecog120_manual_completeness.json` — covers the three manual Stepway Eco-G 120 configurations plus the two Sandero manual configurations; values remain missing for Sandero where no Stepway evidence applies
- `data/reporting/sandero_stepway_ecog120_automatic_completeness.json` — covers the two automatic Stepway Eco-G 120 configurations

This prevents comparison/reporting workflows from rejecting observed master slots as undeclared. Six missing scalar slots for the two non-Stepway Sandero manual configurations were explicitly classified `not_stated` on already reviewed cennik pages 3–4; no Stepway values were projected to those configurations. No value was projected to TCe 110 / Hybrid 155. The historical mixed `configuration_completeness.json` scope was left unchanged.

## No other data changes

No colour, accessory, roof-rail, Media Nav Live option-fitment or 1853 mm dimension import was made. Branch protection and the six required checks were not changed.

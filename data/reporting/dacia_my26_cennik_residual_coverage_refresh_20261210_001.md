# Dacia MY26 Official Polish Cennik Residual Coverage Refresh

Report ID: dacia_my26_cennik_residual_coverage_refresh_20261210_001
Generated: 2026-12-10T12:00:00+01:00
Analysed commit: ee674f13a99b228bc3626db7ed43c7ecb700c3dd
Status: needs_review
Scope: Refresh of official Polish MY26 cennik coverage across Sandero/Sandero Stepway, Duster, Jogger, Bigster, Spring and Striker. Reuses existing master rows and reviewed evidence; excludes brochures, configurator inference, accessories, promotions, financing and all duplicate imports.

## Result

The official Polish MY26 cennik evidence is reconciled across **six model families** and **eight source/date entries**. Current master coverage includes 86 source-configuration links, 93 catalogue-price cells, 66 source-specific price rows, 642 commercial mappings, 704 scalar technical observations, 21 value ranges and 1,273 equipment availability observations.

**No additional cennik fact was confirmed as both missing and safely importable. No master data changed in this refresh.** This is a verified no-op assessment, not a new import.

## Coverage by source

| Model / source date | Source configurations | Catalogue-price cells | Source-specific price rows | Commercial mappings | Scalar observations | Ranges | Availability |
|---|---:|---:|---:|---:|---:|---:|---:|
| Sandero / Sandero Stepway — 2026-11-02 | 19 | 15 | 15 | 209 | 111 | 0 | 27 |
| Duster — 2026-11-02 | 16 | 16 | 0 (16 reused) | 64 | 18 | 0 | 0 |
| Jogger — 2026-10-01 | 12 | 11 | 11 | 54 | 0 | 0 | 0 |
| Jogger — 2026-11-02 | 12 | 11 | 0 (11 reused) | 12 | 0 | 0 | 0 |
| Bigster — 2026-10-01 | 13 | 13 | 13 | 86 | 150 | 0 | 564 |
| Bigster — 2026-11-02 | 0 (intentional) | 13 | 13 | 86 | 0 | 0 | 0 |
| Spring — 2026-02-06 | 3 | 3 | 3 | 10 | 2 | 0 | 0 |
| Striker — 2026-11-02 | 11 | 11 | 11 | 121 | 423 | 21 | 682 |
| **Total** | **86** | **93** | **66** | **642** | **704** | **21** | **1,273** |

Notes:
- Duster's 16 catalogue-price rows are reused from existing history.
- Jogger November reuses all 11 catalogue-price rows and adds 12 dated commercial mappings.
- Bigster November intentionally has no source-configuration links: it is a price/commercial-only revision. Its technical table is dated 2026-10-01 and is already represented by October observations.
- Striker's 423 scalar observations and 21 ranges predate the pages 3–5 equipment import. The 682 availability observations were added by the completed Striker package.

## Current evidence dispositions

### Resolved / reuse only
- Duster page-9 exterior dimensions: 18 observations already present.
- Jogger 2026-10-01 special non-metallic paint discrepancy: corrected to the source-verified 2,700 PLN mapping.
- Bigster November technical-table date and archive coverage: resolved; October technical/equipment rows are reused.
- Spring DC40 POWER-package interpretation and two 155 mm ground-clearance observations: complete.
- Striker pages 3–5: 682 availability observations across 11 configurations and 62 attributes are already imported. The undefined P marker remains excluded.

### Still requiring exact evidence or semantic resolution
- Sandero Eco-G 120 injection and LPG-capacity semantics; interior dimensions and trim descriptors.
- Jogger metallic-paint colour/configuration applicability.
- Bigster HDC grade/drivetrain applicability and additional dimension callouts.
- Spring Electric 70 power/battery conflict and ambiguous dimension callouts.
- Striker CO₂ Hybrid 155, masses, luggage-capacity semantics, tyre applicability and unnamed dimensions.

These are evidence boundaries, not permission to infer values. No further PDF extraction is required for already reviewed pages.

## Decisions and exclusions

- No duplicate catalogue prices, technical observations, ranges or equipment states.
- No applicability inferred from omitted cells, P markers, ambiguous qualifiers or unlabelled dimensions.
- Cennik-only scope; brochures, configurator inference, accessories, promotions and financing are excluded.
- No master rows, IDs, import specifications or source archives were changed.

## Next action

Close this cennik residual refresh as a verified no-op after report/registry validation. Then return to the existing brochure backlog and select the next high-yield source-backed batch using the portfolio readiness and missing-data reports. Reuse completed page reviews; do not repeat cennik work or Jogger page 19.

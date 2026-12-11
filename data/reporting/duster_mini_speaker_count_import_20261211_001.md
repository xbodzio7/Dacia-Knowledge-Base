# Duster Mini 4×4 multimedia import — 2026-12-11

## Package identity

- Package ID: `duster_mini_speaker_count_import_20261211_001`
- Type: source-backed configuration-value and availability import
- Status: complete in PR #1043; merge gated by all six required checks
- Source: `src_pl_duster_mini_brochure_20251020`
- Archived PDF: `PDF/Broszury/DACIA DUSTER mini broszura 20251020.pdf`
- SHA-256: `84040b64bd67391cce4a99ada3021b0ad1a493f9430a666783e4632dd6ce85e8`
- Evidence pages: 15 (Expression), 16 (Journey), 17 (Extreme)

## Imported scalar observations

Six new observations are present in `data/master/configuration_attribute_values.csv`:

| ID | Configuration | Page | Attribute | Value |
|---:|---|---:|---|---:|
| 9039 | Expression Mild Hybrid 130 4×4 manual | 15 | `speaker_count` | 4 |
| 9040 | Expression Hybrid-G 150 4×4 automatic | 15 | `speaker_count` | 4 |
| 9041 | Extreme Mild Hybrid 130 4×4 manual | 17 | `speaker_count` | 4 |
| 9042 | Extreme Hybrid-G 150 4×4 automatic | 17 | `speaker_count` | 4 |
| 9043 | Journey Mild Hybrid 130 4×4 manual | 16 | `speaker_count` | 6 |
| 9044 | Journey Mild Hybrid 130 4×4 manual | 16 | `infotainment_screen_size` | 10 in |

The two page-15/17 speaker-count imports reuse the already reviewed evidence. The Journey values come from the newly reviewed page 16. The existing Journey Hybrid-G 150 4×4 six-speaker and 10-inch observations were retained from the later saved configurator PDF and were not duplicated.

## Imported availability observations

Seven previously missing Journey cells were added from printed page 16:

| ID | Configuration | Attribute | Status |
|---:|---|---|---|
| 11092 | Journey Mild Hybrid 130 4×4 manual | `touchscreen` | standard |
| 11093 | Journey Mild Hybrid 130 4×4 manual | `wireless_smartphone_replication` | standard |
| 11094 | Journey Mild Hybrid 130 4×4 manual | `driver_seat_lumbar_adjustment` | standard |
| 11095 | Journey Mild Hybrid 130 4×4 manual | `side_mirrors_folding` | standard |
| 11096 | Journey Mild Hybrid 130 4×4 manual | `youclip_phone_holder` | standard |
| 11097 | Journey Mild Hybrid 130 4×4 manual | `adaptive_cruise_control` | not_available |
| 11098 | Journey Hybrid-G 150 4×4 automatic | `wireless_smartphone_replication` | standard |

The adaptive-cruise-control exclusion follows the printed footnote: the feature is restricted to 155 hybrid and 150 hybrid-G 4×4 versions. It is not projected to Mild Hybrid 130.

## Completeness

The two existing Duster 4×4 completeness scopes now have complete speaker-count coverage:
- Mild Hybrid 130 4×4: 3/3 configurations present.
- Hybrid-G 150 4×4: 3/3 configurations present.

The Journey 10-inch screen-size observation is recorded, but screen size is not added as a completeness slot because the Expression and Extreme pages are not reprocessed in this extension. Individual Journey availability cells are retained without projecting unreviewed trim states.

## Validation and close-out

- Source identity, archived SHA-256 and source/configuration links are retained.
- No existing master observation was overwritten.
- The existing 4×4 source configuration relationships were reused.
- Focused tests cover the two Journey scalar import specs and seven availability records.
- Generated baseline counters are intentionally not hand-edited. Run Baseline Repair from `main` with `pr_number=1043`; merge only after all six required checks pass on the final exact head and the branch is zero commits behind `main`.

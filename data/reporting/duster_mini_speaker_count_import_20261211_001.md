# Duster Mini 4×4 multimedia import — 2026-12-11

Report ID: duster_mini_speaker_count_import_20261211_001
Generated: 2026-12-12T00:41:00+01:00
Analysed commit: 29ab6f46d1286fb732b66c5cefdfa4c431b1e09a
Status: needs_review
Scope: Duster Mini 4×4 multimedia observations and availability from printed brochure pages 15–17 across six configurations.

## Package identity

- Package ID: `duster_mini_speaker_count_import_20261211_001`
- Type: source-backed configuration-value and availability import
- Status: complete in PR #1043; merge gated by all six required checks
- Source: `src_pl_duster_mini_brochure_20251020`
- Archived PDF: `PDF/Broszury/DACIA DUSTER mini broszura 20251020.pdf`
- SHA-256: `84040b64bd67391cce4a99ada3021b0ad1a493f9430a666783e4632dd6ce85e8`
- Evidence pages: 15 (Expression; previously reviewed), 16 (Journey; newly reviewed), 17 (Extreme; previously reviewed)

## Imported scalar observations

Twelve observations are registered:

| ID | Configuration | Page | Attribute | Value |
|---:|---|---:|---|---:|
| 9039 | Expression Mild Hybrid 130 4×4 manual | 15 | `speaker_count` | 4 |
| 9040 | Expression Hybrid-G 150 4×4 automatic | 15 | `speaker_count` | 4 |
| 9041 | Extreme Mild Hybrid 130 4×4 manual | 17 | `speaker_count` | 4 |
| 9042 | Extreme Hybrid-G 150 4×4 automatic | 17 | `speaker_count` | 4 |
| 9043 | Journey Mild Hybrid 130 4×4 manual | 16 | `speaker_count` | 6 |
| 9044 | Journey Mild Hybrid 130 4×4 manual | 16 | `infotainment_screen_size` | 10 in |
| 9045 | Journey Hybrid-G 150 4×4 automatic | 16 | `speaker_count` | 6 |
| 9046 | Expression Mild Hybrid 130 4×4 manual | 15 | `infotainment_screen_size` | 10 in |
| 9047 | Expression Hybrid-G 150 4×4 automatic | 15 | `infotainment_screen_size` | 10 in |
| 9048 | Journey Hybrid-G 150 4×4 automatic | 16 | `infotainment_screen_size` | 10 in |
| 9049 | Extreme Mild Hybrid 130 4×4 manual | 17 | `infotainment_screen_size` | 10 in |
| 9050 | Extreme Hybrid-G 150 4×4 automatic | 17 | `infotainment_screen_size` | 10 in |

The later Journey Hybrid-G 150 4×4 six-speaker and 10-inch observations from its saved configurator PDF are retained. Earlier brochure observations (2025-10-20) are separately recorded because they predate the 2026-07-03 price-list scope date; the two source/date records are not duplicates.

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

## Source-date completeness

Both existing Duster 4×4 price-list scopes include `speaker_count` and `infotainment_screen_size`. All six brochure observations for each attribute are dated 2025-10-20 and precede the respective price-list source dates:
- Mild Hybrid 130 4×4: 3/3 for speaker count and 3/3 for screen size.
- Hybrid-G 150 4×4: 3/3 for speaker count and 3/3 for screen size.

## Validation and close-out

- Source identity, archived SHA-256 and all six source/configuration links are verified.
- No existing master observation was overwritten.
- Four page-15/17 speaker-count records and four page-15/17 screen-size records reuse the previous review; only page 16 was newly reviewed.
- Eight page-specific scalar import specs and one availability import spec are registered.
- Focused tests cover all twelve scalar observations and seven availability records.
- Report metadata pins exact input Git blob SHA and SHA-256 values.
- Generated baseline counters are intentionally not hand-edited. Run Baseline Repair from `main` with `pr_number=1043`; merge only after all six required checks pass on the final exact head and the branch is zero commits behind `main`.


## Impact revalidation deferral

The shared master scalar CSV changed in PR #1049. The twelve appended observations are exclusively Sandero hatchback and do not overlap this Duster report's configurations, but the repository-wide analytical impact gate requires paired report revalidation. Deferred pending a dedicated impact review; do not treat this report as current.

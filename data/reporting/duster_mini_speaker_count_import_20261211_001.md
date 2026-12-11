# Duster Mini brochure speaker-count import

- Package: `duster_mini_speaker_count_import_20261211_001`
- Status: `complete` in PR #1043; merge remains gated by all six required checks
- Source: `src_pl_duster_mini_brochure_20251020`
- Document date: 2025-10-20
- Source PDF: `PDF/Broszury/DACIA DUSTER mini broszura 20251020.pdf`
- SHA-256: `84040b64bd67391cce4a99ada3021b0ad1a493f9430a666783e4632dd6ce85e8`
- Reviewed PDF pages: 15 (Expression) and 17 (Extreme)

## Imported observations

| ID | Configuration | Trim | Powertrain | Page | Attribute | Value |
|---:|---|---|---|---:|---|---:|
| 9039 | `duster_iii_expression_mildhybrid130_4x4_manual` | Expression | Mild Hybrid 130 4×4 manual | 15 | `speaker_count` | 4 |
| 9040 | `duster_iii_expression_hybridg150_4x4_automatic` | Expression | Hybrid-G 150 4×4 automatic | 15 | `speaker_count` | 4 |
| 9041 | `duster_iii_extreme_mildhybrid130_4x4_manual` | Extreme | Mild Hybrid 130 4×4 manual | 17 | `speaker_count` | 4 |
| 9042 | `duster_iii_extreme_hybridg150_4x4_automatic` | Extreme | Hybrid-G 150 4×4 automatic | 17 | `speaker_count` | 4 |

The two page-specific declarative import specifications preserve the separate printed evidence locations. All four source/configuration links already exist and were reused; no source registry or configuration identity was added.

## Evidence boundary

The brochure identifies the standard Media Display as a four-speaker system for Expression and Extreme. Media Nav Live with six speakers belongs to an optional Techno package and is not substituted for the base configuration's speaker count. Existing Journey observations are preserved; no value is copied between powertrains or trims. The separate Journey Mild Hybrid 130 4×4 configuration is outside this four-record import and remains an explicit missing speaker-count slot.

## Completeness scope

Speaker-count completeness is integrated into the two existing Duster model/powertrain scopes, preserving the repository's one-scope-per-active-configuration contract:

- `duster_mildhybrid130_4x4_completeness.json`: 3 expected, 2 present, 1 missing. The Journey Mild Hybrid 130 4×4 slot remains unfilled; no value is inferred.
- `duster_hybridg150_4x4_completeness.json`: 3 expected, 3 present, 0 missing. The existing Journey observation (6 speakers, from its own dated configurator source) is preserved.

## Pull request

- PR: #1043 — `data: import Duster Mini speaker counts for four 4×4 configurations`
- Package evidence commit: `706851536c86f1a1ba9e4e799d882a0db78c0468`

## Validation target

- Master configuration values: 9,007 → 9,011.
- Master rows: 24,238 → 24,242.
- Configuration-value import specs: 246 → 248.
- Unit-test count: 2,073 → 2,074 (one focused regression test).
- No existing values overwritten; no duplicate observations added.
- The committed portfolio missing-data report remains `needs_review` until the next backlog-refresh package regenerates it from the new scopes.

# Duster Mini speaker-count import — 2026-12-11

## Package identity

- Package ID: `duster_mini_speaker_count_import_20261211_001`
- Type: source-backed configuration-value import
- Status: complete in PR #1043; merge gated by all six required checks
- Pull Request: #1043
- Package evidence commit: `706851536c86f1a1ba9e4e799d882a0db78c0468`
- Source: `src_pl_duster_mini_brochure_20251020`
- Source file: `PDF/Broszury/DACIA DUSTER mini broszura 20251020.pdf`
- Source SHA-256: `84040b64bd67391cce4a99ada3021b0ad1a493f9430a666783e4632dd6ce85e8`
- Source date: 2025-10-20
- Evidence pages: PDF page 15 (Expression) and PDF page 17 (Extreme)

## Exact import

Four new scalar observations were added to `data/master/configuration_attribute_values.csv`:

| ID | Configuration | Page | Attribute | Value |
|---:|---|---:|---|---:|
| 9039 | `duster_iii_expression_mildhybrid130_4x4_manual` | 15 | `speaker_count` | 4 |
| 9040 | `duster_iii_expression_hybridg150_4x4_automatic` | 15 | `speaker_count` | 4 |
| 9041 | `duster_iii_extreme_mildhybrid130_4x4_manual` | 17 | `speaker_count` | 4 |
| 9042 | `duster_iii_extreme_hybridg150_4x4_automatic` | 17 | `speaker_count` | 4 |

The existing canonical `speaker_count` attribute was reused. No new attribute or configuration identity was created. Two page-specific import specs preserve the exact page provenance:
- `data/imports/configuration_values/duster-mini-page15-expression-speaker-count-20251020.json`
- `data/imports/configuration_values/duster-mini-page17-extreme-speaker-count-20251020.json`

All four source/configuration links already existed in `data/master/source_configurations.csv`; no duplicate link was added.

## Evidence boundaries

- Expression and Extreme base configurations use Media Display with four speakers.
- Media Nav Live with six speakers is an optional Techno package. Its optional six-speaker state is not written as the base-configuration value.
- Existing Journey observations are not overwritten.
- No value is copied between powertrains or trim levels. The separate Journey Mild Hybrid 130 4×4 configuration is not part of this four-configuration import and remains unfilled until exact evidence is reviewed.
- The previous PDF review of pages 15 and 17 is reused. No PDF re-extraction or repeat review is claimed.

## Completeness contract

Two new source-specific scopes cover only the four imported configurations:
- `duster_mildhybrid130_4x4_speaker_count_completeness.json`: 2 configurations, 2 expected slots, 2 present, 0 missing.
- `duster_hybridg150_4x4_speaker_count_completeness.json`: 2 configurations, 2 expected slots, 2 present, 0 missing.

The existing wider Duster completeness scopes are left unchanged; this avoids introducing an unreviewed Journey slot into either powertrain group.

## Expected repository deltas

- Configuration values: 9,007 → 9,011 (+4).
- Master rows: 24,238 → 24,242 (+4).
- Configuration-value import specs: 246 → 248 (+2).
- Tests: 2,073 → 2,074 (+1 focused regression test).
- Availability records, ranges, attributes and categories: unchanged.

The committed portfolio missing-data report remains `needs_review`; it predates this import and the two new scopes. The next package must regenerate the canonical portfolio backlog. The 2026-12-11 diagnostic artifact from PR #1042 remains a pre-import snapshot and must not be presented as the current backlog.

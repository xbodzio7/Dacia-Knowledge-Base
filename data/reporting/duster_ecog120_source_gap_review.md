# Duster Eco-G 120 Essential source-gap review — 2026-08-01

- Model: Duster
- Configuration: `duster_iii_essential_ecog120_4x2_manual`
- Source: `src_pl_duster_price_my26_py25_20260206`
- Source file: `PDF/Cenniki/DACIA DUSTER cennik MY26 PY25.pdf`
- Source SHA-256: `f6126fd4546031c643248b0e19639aa5736e54f8088567460681c938be3932b7`
- Source date: 2026-02-06
- Review as-of: 2026-08-01

## Finding

The historical Duster Eco-G 120 manual scope now includes `speaker_count`. The source-backed 2025 brochure records cover Expression (4), Extreme (4) and Journey (6), but do not cover the Essential trim. The 2026-02-06 Duster price list does not state a speaker count for Essential.

## Decision

- Classification: `source_exhausted_not_stated`
- Remaining slot: `speaker_count` for `duster_iii_essential_ecog120_4x2_manual`
- No scalar or range import is authorized from this source.
- The exact configurator observation `speaker_count=4` dated 2026-08-09 is excluded from this historical cutoff; it must not be backdated.
- No value is inferred from Expression, Extreme, Journey or sibling powertrains.

## Boundary

The historical 2026-02-06 completeness view retains one explicit missing slot. The current master may contain a later exact Essential observation, but it does not change what was documented by the 2026-02-06 source.

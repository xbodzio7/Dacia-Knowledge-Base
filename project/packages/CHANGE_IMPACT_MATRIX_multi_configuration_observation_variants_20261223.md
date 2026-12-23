# Change-impact matrix — multi-configuration observation variants

## Package identity

- Package: `multi_configuration_observation_variant_review_20261223`
- Base: `70f997541a13374ee0a9987ab8402f58900c9565`
- Scope: review-only canonical Ollama candidate triage.
- Source/evidence: Striker MY26 retained candidate reports and canonical master snapshot; no new source facts or master rows.

## Change inventory

| Entity | Added | Changed | Removed | Impact |
|---|---:|---:|---:|---|
| Master observations | 0 | 0 | 0 | No CSV master data changed. |
| Candidate triage logic | 0 | 1 | 0 | Multi-configuration candidates are evaluated for exact coverage before any conflict classification. |
| Review evidence | 0 | 1 | 0 | Existing values are exposed per configuration for human review. |
| Import specifications | 0 | 0 | 0 | Import remains prohibited. |

## Change-impact matrix

| Area | Result | Evidence | Notes |
|---|---|---|---|
| Canonical registries | PASS | `data/master/configuration_attribute_values.csv` | Read-only; no IDs or observations changed. |
| Configuration inventory | PASS | `data/master/source_configurations.csv` | Linked configurations remain unchanged; no inferred assignment. |
| Portfolio summaries | N/A | `project/state.json` | No master counts changed. |
| Comparison scopes | N/A | `data/reporting/configuration_completeness.json` | No comparison scope changed. |
| Reports | PASS | `tools/dkb_ollama_candidate_canonical_triage.py` | Multi-configuration variants are review evidence, not conflicts merely because one configuration has multiple valid values. |
| Exports and release assets | N/A | No customer-facing exports changed. |
| Historical tests | PASS | `tests/test_dkb_ollama_candidate_canonical_triage.py` | Existing test method extended; test-method baseline unchanged. |
| Tooling | PASS | Canonical triage helper | No fuzzy matching, import-spec writer or master write path added. |
| Generated documentation | N/A | No generated state counters changed. |
| CI | Pending | Exact PR head | All required checks remain mandatory. |

## Regression and safety contract

- Multi-configuration candidate values are checked against exact observations for each linked configuration.
- Existing observation values are exposed by configuration so a reviewer can distinguish valid variants (e.g. petrol/LPG or trim-specific values) from true duplicate-data defects.
- If the candidate exactly matches all configurations: `already_present`.
- If it matches only some: `partially_present_multi_configuration`.
- If it matches none and has no explicit per-configuration assignment: `needs_configuration_review`.
- Multiple existing values within one of several linked configurations do not alone prove a duplicate conflict.
- A single explicitly linked configuration may still be flagged for conflicting values pending review.
- `importable_count=0`; no import specs; no master writes.
- No PDF extraction/rendering, Ollama generation, local task rerun, candidate overwrite, branch-protection change or required-check change.

## Closure

- Tested head SHA: pending.
- Merge: only after exact-head required checks pass.

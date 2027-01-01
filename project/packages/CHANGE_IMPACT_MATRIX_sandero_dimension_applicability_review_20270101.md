# Change-impact matrix — Sandero dimension applicability review

## Package identity

- Package: `sandero_dimension_applicability_review_20270101`
- Base: current `main` after PR #1362 merge
- Candidate head SHA: pending exact-head validation
- Change owner: owner-authorized full portfolio missing-value audit
- Source/evidence IDs: `src_pl_sandero_stepway_price_my26_20260811` (registry ID 109); `src_pl_sandero_stepway_price_my26_20261102` (registry ID 127)
- Scope: reconcile retained page-6 model-level dimensions, canonical mappings, exact configuration applicability and dated front-overhang discrepancy. No master-data import.

## Change inventory

| Entity type | Exact IDs / paths | Added | Changed | Removed | Evidence / reason |
|---|---|---:|---:|---:|---|
| Source evidence review | project/sources/sandero_stepway_price_my26_20260811_full_extract.json; project/sources/sandero_stepway_price_my26_20261102_import_spec.json | 0 | 0 | 0 | Existing retained extracts reviewed; no re-extraction |
| Applicability decision | project/sources/sandero_dimension_applicability_review_20270101.md | 1 | 0 | 0 | Record the explicit no-cross-grade/no-cross-powertrain boundary and preserve all dated observations |
| Project state / continuity | project/state.json; project/SESSION_CONTINUITY.md | 0 | 2 | 0 | Close the deferred review and set the next audit action |
| Master data | configurations, values, availability, sources, source mappings, attributes | 0 | 0 | 0 | No master-data changes |
| Reports / exports / release assets | existing reports, comparator outputs, tags and release files | 0 | 0 | 0 | No analytical counts or public assets changed; 1.22.0 remains paused |

## Change-impact matrix

| Area | Required evidence | Result (PASS / FAIL / N/A) | Evidence (command: ... / artifact: ...) | Notes / unresolved items |
|---|---|---|---|---|
| Source provenance | Exact source identity, date and retained evidence | PASS | artifact: project/sources/sandero_stepway_price_my26_20260811_full_extract.json | Full extract and visual page-6 review already exist; no repeat extraction |
| Canonical attribute mapping | One-to-one semantic mapping and preservation of unmapped source facts | PASS | artifact: data/master/attributes.csv | Eleven dimensions map to existing canonical attributes; three distinct interior callouts do not map safely and remain unmapped |
| Configuration applicability | Exact model/grade/powertrain scope supported by source | PASS | artifact: project/sources/sandero_dimension_applicability_review_20270101.md | General document-to-configuration links do not establish dimension-specific applicability; explicit source policy prohibits cross-grade/powertrain inference |
| Temporal reconciliation | Dated conflicting observations retained without silent overwrite | PASS | artifact: project/sources/sandero_stepway_price_my26_20261102_import_spec.json | August front overhang 835 mm and November Sandero front overhang 833 mm remain separate dated facts; November has no Stepway dimension slots |
| Master data | Only exact source-confirmed facts imported | N/A | artifact: data/master/configuration_attribute_values.csv | No master-data rows or source mappings are changed because the applicability threshold is not met |
| Reports and comparator | Derived counts and consumer outputs remain consistent | N/A | artifact: data/reporting/existing_configuration_missing_data_analysis.json | No data or count change; 27 technical and 10 unique equipment gaps remain in 86 source-scoped configurations |
| Generated documentation | Canonical state and generated summary remain consistent | PASS | artifact: project/state.json | State and continuity record the completed boundary review and next audit action; no generated summary field changes |
| Release assets | Publication remains separately authorized | N/A | artifact: .github/workflows/publish-approved-data-product.yml | No release asset, tag or publication change; version 1.22.0 remains paused |
| CI | Required checks pass on exact final head | N/A | artifact: .github/workflows/quality.yml | No workflow or protection setting is changed; all six required checks must pass on the same final head before merge |

## Closure

- Final tested head SHA: pending exact-head CI
- Required checks: Python 3.10, Python 3.13, Python 3.14, Package workflow / Windows, Generated documentation / documentation-baseline --check, Repository state / project-state --check
- Unresolved: exact applicability of August model-level measurements to individual configurations; three interior callouts have no canonical attribute; the dated 835/833 mm front-overhang discrepancy remains.
- Next: resume the 27 technical and 10 unique equipment gaps in the 86 source-scoped configurations.
- Merge only after all six required checks pass on the same final head SHA. Do not publish 1.22.0.

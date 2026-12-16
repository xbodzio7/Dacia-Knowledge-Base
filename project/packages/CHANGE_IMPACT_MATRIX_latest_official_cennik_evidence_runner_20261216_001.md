# Change-impact matrix — six-family current-cennik evidence runner

## Package identity

- Package: `latest_official_cennik_current_state_reconciliation_20261215_001`
- Change: read-only page-evidence reconciliation runner and Autonomous Engine allowlist integration.
- Base SHA: `fd3b93f387808f258a3fd942cb08752ac1eed5a3`
- Branch: `feature/six-family-cennik-page-evidence-runner-20261216`
- Master-data mutation: none.

## Change inventory

| Area | Changed artifact | Effect |
|---|---|---|
| Runner | `tools/official_cennik_current_state_reconciliation.py` | Validates six current source hashes, physical PDF page counts, explicit evidence coverage for every page, SHA-256 and Git blob fingerprints for retained page reports, master input fingerprints and six existing importer contracts. |
| Autonomous execution | `tools/dkb_autonomous_engine_executor.py` | Replaces the old cennik contract-only preflight with the new read-only evidence runner for the fixed canonical package. |
| Tests | `tests/test_official_cennik_current_state_reconciliation.py` | Guards six-source coverage, all physical page numbers, retained evidence references and fingerprints, current Bigster page-6 voltage revalidation provenance, and non-blocking named deferrals. |

## Change-impact matrix

| Area | Required evidence | Result | Evidence / notes |
|---|---|---|---|
| Canonical registries | Current source manifest and source registry identity | PASS by existing preflight; rechecked at runtime | The runner calls the current source preflight, including archived-byte SHA-256 and source/configuration links. |
| Configuration inventory | Exact source/configuration applicability | PASS by six importer contracts | Existing six fixed importers run in read-only check mode; no configuration IDs are added or changed. |
| Portfolio summaries | Derived counts consistent with master | N/A | No portfolio summary or derived output is modified. |
| Comparison scopes | Supported inclusion and scope totals | N/A | No comparison definitions are modified. |
| Reports | Every physical page has retained evidence and a disposition | PASS when runner executes | Explicit page registry covers 9 Sandero, 10 Duster, 9 Jogger, 8 Bigster, 7 Spring and 8 Striker pages. Missing files/pages fail closed; every retained page report is fingerprinted by SHA-256 and Git blob SHA. |
| Exports and release assets | Deterministic output and no unintended release changes | N/A | No exports or release assets are changed. |
| Historical tests | Focused runner contract tests | Pending CI | New tests validate the page map and all referenced evidence files. |
| Tooling | Read-only behavior and safe command allowlist | PASS by design; verify in CI | No shell input, no arbitrary commands, no PDF extraction/rendering, no import/apply operation, no master-data writes. |
| Generated documentation | Baseline remains valid | Pending CI | No generated documentation files are edited. |
| CI | Six required checks pass on exact PR head | Pending CI | Merge only after all six required checks pass on the final exact head. |

## Evidence coverage registry

- Sandero / Sandero Stepway: pages 1–9, existing nine-page cennik reconciliation report.
- Duster: pages 1–10, existing ten-page commercial reconciliation report; page 10 is legal/commercial context and is not vehicle master data.
- Jogger: pages 1–9, existing current-source registration and paint reconciliation report.
- Bigster: page 1 catalogue prices; pages 2, 3, 7 and 8 retained visual evidence; pages 4–5 commercial matrix; page 6 technical table, dated Hybrid 155 voltage import and 2026-12-16 impact revalidation.
- Spring: pages 1–7, existing price/commercial matrix reconciliation report with named cell dispositions.
- Striker: page 1 catalogue prices; pages 2 and 8 retained text-artifact review; pages 3–5 equipment/options/package matrices; pages 6–7 technical review.

## Explicit non-goals and safety

- No master-data writes or imports.
- No PDF download, extraction, OCR or rendering; existing archived PDF bytes are only hashed and page-count checked.
- No repeated review of pages with retained evidence.
- No automatic semantic inference from ambiguous cells, footnotes or markers.
- Bigster page-7 4x2/4x4 dimension pairing and other named conflicts remain non-blocking deferrals.
- A PASS validates archive identity, page coverage, retained evidence references and their exact byte fingerprints, plus importer contracts. It does not claim that semantic deferrals are resolved or that the runner independently OCR-parses every printed cell.

## Closure

The runner's machine-readable output is intended to become the refreshed durable coverage report after its first successful execution on the current main tree. Until then, the package remains in progress and no master data is changed.

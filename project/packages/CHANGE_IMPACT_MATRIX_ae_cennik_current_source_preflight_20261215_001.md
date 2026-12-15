# Change Impact Matrix — AE Current-Cennik Source Preflight

**Package:** `ae_cennik_current_source_preflight_20261215_001`  
**Base:** `f20b7395c3b03c67d55c22106cfdca26f30b20ea`  
**Scope:** Add one exact, read-only preflight executor for the canonical queued current-cennik package. This is not the six-family reconciliation itself.

| Layer | Affected path | Change / validation |
|---|---|---|
| AE executor | `tools/dkb_autonomous_engine_executor.py` | Adds a separate exact package-ID preflight registry; preserves the existing ready-only executor registry and unknown-package fail-closed behavior. |
| Source validation | `tools/official_cennik_current_source_preflight.py` | Verifies six current manifest entries, source registry identity, actual archived PDF SHA-256, current-source configuration links, referenced configuration existence, and historical-role non-blocking metadata. |
| Regression tests | `tools/dkb_autonomous_engine_contract.py` | Adds isolated temporary-fixture assertions for valid inputs, archived-byte hash mismatch and missing source/configuration links. No new test-discovery count or canonical baseline change. |
| AE safety contract | `tools/dkb_autonomous_engine_contract.py` | Guards the exact cennik package/kind allowlist and confirms other queued/unknown packages do not gain executors. |
| AE documentation | `project/DKB_AUTONOMOUS_ENGINE_PHASE_2.md` | Records the preflight-only boundary and runtime acceptance criteria. |
| Master data / source evidence | No master CSV, source PDF, import specification or source registry content is changed. | Read-only inputs only; no imports or evidence reinterpretation. |
| Canonical state / generated summary | No change. | The cennik package remains planned; no manual state or generated-summary edit. |
| Reports / report registry | No change. | No analytical report is generated or registered by this preflight. |
| CI / workflow / branch protection | No workflow or protection change. | Existing six required checks remain unchanged; AE execution is observed after merge. |

## Safety and scope boundaries

- No arbitrary command, path, argument, shell text or PR-controlled executable input is accepted.
- The new preflight is permitted for only `latest_official_cennik_current_state_reconciliation_20261215_001` with kind `source_cennik_reconciliation`.
- A queued package can receive only a read-only prerequisite check; this does not change planner activation semantics.
- The preflight does not validate PDF page counts or source-cell content and cannot be reported as a completed source-to-master reconciliation.
- Historical sources remain non-blocking and their `sources.csv.status=active` lifecycle value is not modified.
- All existing exact-head CI, source-fidelity, package-state and merge gates remain mandatory.

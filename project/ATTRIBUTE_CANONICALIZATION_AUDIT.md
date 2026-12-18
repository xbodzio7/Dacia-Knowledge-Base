# Canonical attribute identity — duplicate audit

**Audit date:** 2026-12-18  
**Base commit:** `d67369fce058ba220722a6ae2fcedc0aa1012430`  
**Scope:** all 418 definitions in `data/master/attributes.csv`, scalar values, equipment availability and value-range master data.  
**Purpose:** identify duplicate or near-duplicate attribute identities without deleting observations or weakening source provenance.

## Baseline examined

- Attribute definitions: **418**
- Scalar configuration observations: **9,043**
- Equipment availability observations: **11,098**
- Configuration value ranges: **472**

The review compares code/name/description, data type and unit, same-configuration overlap, values, availability coverage and measurement qualifiers. A matching English/Polish label alone is not sufficient to merge two attributes.

## Findings

The machine-readable candidate register is `data/reporting/attribute_alias_candidates_20261218.csv`. It distinguishes strong alias candidates, unresolved semantic overlaps, conflicting values, definition errors and intentionally distinct measurement concepts.

### Highest-confidence duplicate candidates

1. **`drive_layout` → `drive_type`** — 75 same-configuration pairs. The data contains Polish `przedni` alongside English `fwd`. Importantly, an existing regression test already requires the canonical enum `drive_type=fwd` for seven exact Sandero source/configuration pairs and explicitly forbids parallel `drive_layout` / `drivetrain_type` observations for those sources. This is strong evidence that `drive_type` is the intended canonical concept; remaining legacy values still need controlled normalization and a full reference scan. No observation should be discarded.
2. **`vehicle_length` → `overall_length`** — same overall-length meaning and unit; the former has no scalar observations, while the latter has 99.
3. **`vehicle_height` → `overall_height`** — same overall-height meaning and unit; the former has no scalar observations, while the latter has 108.
4. **`cylinder_count` → `number_of_cylinders`** — same meaning; 156 observations use the former and none use the latter.
5. **`number_of_gears` → `gear_count`** — same forward-gear count meaning; 135 observations use `gear_count` and none use `number_of_gears`.

These are strong semantic candidates, not authorization for immediate destructive migration. Before changing the master, inspect every import specification, enum-domain mapping, source-mapping file, report, filter, export and historical observation that references either code.

### Important overlaps that must not be collapsed yet

- **Turning circle:** 51 same-configuration pairs between `turning_circle` and `turning_circle_between_kerbs` have identical values. The generic definition does not establish the same measurement basis, so preserve both pending source-definition verification. `turning_circle_wheel_track` is distinct: 13 overlapping configurations have different values.
- **Traction motor power:** 12 same-configuration pairs differ in all 12 cases (including 36 vs 35 kW for Jogger Hybrid155). This is a real conflict, not a duplicate to merge.
- **Traction motor torque:** 12 overlapping pairs match at 205 Nm, but `electric_motor_torque` also contains 137 Nm observations. The wider motor scope is not yet proven equivalent.
- **Width:** `overall_width` explicitly excludes mirrors, while `vehicle_width` is less precise. Retain the measurement-basis check even though the latter currently has no values.
- **Fog lights:** generic `fog_lights` and `fog_lights_front` have different configuration coverage and no overlapping configurations. The generic label may include a different scope.
- **Cargo VDA variants:** cargo volume to luggage-cover height and to seat-back height are distinct loading endpoints; they are not duplicates.

### Definition defects

`transmission_type` and `drivetrain_type` are both described as FWD/RWD/AWD drivetrain configuration, while `gearbox_type` already describes manual/automatic/CVT/dual-clutch transmission. These definitions are misleading and should be corrected only after checking all references. No scalar observations were found under the two defective codes.

## Safe implementation sequence

1. Freeze this candidate register as the review baseline; do not rename or delete master attributes in this audit.
2. Inspect all references to the five strongest candidates, including scalar, availability, range, enum-domain, import-spec, reporting, application and export contracts.
3. Add a canonical alias/label layer that maps display labels and verified source synonyms to stable canonical codes. Keep legacy codes readable during migration.
4. Add an importer/validator guard that rejects new observations under a verified alias code and reports the canonical code to use.
5. Migrate only when the target key is unambiguous. Preserve observation IDs where possible, source code, dates, notes and source links; if records collide, retain both source observations and resolve by evidence rather than dropping one.
6. Reconcile all reports, filters, generated products and SQLite exports; then mark legacy aliases deprecated only after zero live references remain.


## Implemented safeguards (PR #1144)

The first non-destructive implementation is prepared on the follow-up branch:

- `data/master/attribute_aliases.csv` registers five high-confidence legacy aliases as `read_legacy_only`.
- `tools/validators/attribute_aliases.py` validates direct alias-to-canonical relationships and rejects new writes under aliases.
- Declarative scalar and range importers enforce the alias registry before building import rows.
- The active configurator PDF importer and the retained Sandero Stepway full-modal reconciliation/materializer use canonical `drive_type`, not `drive_layout`.
- The controlled `drive_type` enum now includes a neutral `4x2` value. Only explicit `przedni` is normalized to `fwd`; `4x2` is not inferred to identify an axle.
- The active completeness scope no longer contains a second `drive_layout` slot.

The 70 historical `drive_layout` observations remain unchanged. The follow-up migration must reconcile each source/configuration pair against any existing `drive_type` observation, preserve the original source lineage and defer any disagreement. No historical observation is deleted as part of the guardrail change.

## Explicit non-actions

- No master observations were changed or deleted.
- No attribute definitions were renamed or removed.
- No conflicting values were normalized or overwritten.
- No PDF extraction or source reprocessing was performed.

This is intentional: the audit found concrete duplicate identities, but a safe migration requires a complete reference graph and a backward-compatible canonical mapping layer.

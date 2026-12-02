# Change-impact matrix — Stepway brochure page-19 historical availability

## Package identity

- Package: `sandero_stepway_brochure_page19_historical_availability_20261202_001`
- Base `main` SHA: `7d99eca79067527a51eba8292a53dfc316a401bf`
- Source: `src_pl_sandero_stepway_brochure_20260202`
- Source PDF SHA-256: `800e6e6df78e55e9fd3ac270dd5df26447c82830c92ced112ee83c3b44595d48`
- Printed page: 19
- Proposed scope: 15 historical availability observations across five exact source-linked Stepway Eco-G 120 configurations and three existing attributes.
- Application state: **prepared, not applied**. No master CSV, source registry or canonical project state is changed by this package branch.

## Evidence and scope

The registered brochure source has exactly five `source_configurations` relationships:

1. Stepway Essential Eco-G 120 manual
2. Stepway Expression Eco-G 120 manual
3. Stepway Expression Eco-G 120 automatic
4. Stepway Extreme Eco-G 120 manual
5. Stepway Extreme Eco-G 120 automatic

No TCe 110 or Hybrid 155 configuration is linked to this brochure source. The proposed records are restricted to those five configurations.

The page-19 visual cross-reference identifies three grade-column rows:

| Attribute | Essential | Expression | Extreme |
|---|---|---|---|
| Heated front seats | standard | optional | optional |
| Media Display | optional | standard | standard |
| Rear USB-C ports | optional | standard | standard |

The grade-level markers are applied to the five exact Eco-G configurations linked to the source. The automatic and manual variants within a grade receive the same February brochure state because the brochure matrix does not distinguish transmissions for these rows. This is a dated source statement, not an inference from the later cennik.

## Proposed records

- 5 × `heated_front_seats`
- 5 × `media_display_system`
- 5 × `rear_usb_c_ports`
- Proposed IDs: 10400–10414, based on the verified current maximum availability ID 10399 at the base SHA.
- Natural key: configuration + attribute + observation date + source.
- Observation date: 2026-02-02.
- The specification records original legend markers in notes and preserves the page-19 marker interpretation.

## Historical and ambiguity boundaries

- The 2026-07-03 cennik remains a later, separate source state. It records Essential heated seats and Media Display as unavailable; Expression/Extreme heated seats as optional; and rear USB-C with a transmission-specific Expression split. The February observations must not overwrite or be projected onto those later records.
- The page-19 Media Nav Live row is excluded because its Extreme standard marker conflicts with the page-15 presentation of the Extreme navigation package as optional and with the later cennik's optional package treatment.
- The alternate centre-console presentation is excluded because the current single-string value model does not safely encode simultaneous base and optional console variants.
- The two original page-19 unresolved candidate chunks remain unchanged. This package's row/grade crosswalk is a separate visual reconciliation; it does not retroactively attach evidence signatures to the 70 unresolved fragments.
- The source registry note remains "Source registration only" until a complete source-wide reconciliation report supports a lifecycle change.

## Change-impact matrix

| Area | Expected impact | Status |
|---|---|---|
| Models, versions, configurations | No changes; reuse exact existing entities | N/A |
| Source registry | No changes; reuse archived source and exact SHA | PASS — source identity matched |
| Source-configuration links | No changes; five exact Eco-G 120 links reused | PASS — exact set checked |
| Availability master | 15 new historical rows proposed; not applied | PENDING — supported application step |
| Existing dated observations | No overwrite or re-dating | PASS — all 15 natural keys absent at base SHA |
| Attributes / categories / enums | Reuse three existing attributes and controlled availability states | PASS — no schema expansion |
| Reporting scopes and generated reports | No update until master application and report dependency review | PENDING |
| Tests | Source identity, exact configuration scope, marker mapping, natural-key uniqueness, no existing-row collision | PENDING — GitHub CI on exact PR head |
| Generated documentation / project state | No lifecycle transition; canonical package remains planned | PENDING — do not update before import closure |
| Release assets | No direct release build or publication in this package | N/A |

## Execution boundary

The repository has no generic availability-import command in `tools/dkb.py`; its generic import commands cover configuration scalar values and value ranges. The Duster and Spring availability packages use package-specific import specifications and tests. This package therefore needs a dedicated, source-hash-checked availability importer or an explicitly supported extension to the existing importer contract.

Do not edit `data/master/configuration_attribute_availability.csv` directly. Do not mark the package complete, update `project/state.json`, or claim the 15 records are imported until a supported importer applies the specification and verifies the exact rows. This branch currently adds only the declarative specification and a regression test that confirms its source/scope and confirms that the master rows remain unapplied.

## Failure prevention

- The test pins the exact five source-linked configurations, source PDF hash, date and 15 unique natural keys.
- The test asserts the 15 records are absent from the master at the reviewed base, preventing an accidental duplicate import.
- Historical observations remain date/source-specific; later cennik states are never treated as replacements for the February source.
- Out-of-scope powertrains, unresolved Media Nav Live and alternate centre-console evidence are explicit non-imports.
- Importer implementation must re-check the live master maximum ID and natural keys at apply time; it must not rely solely on the proposed IDs if main has advanced.

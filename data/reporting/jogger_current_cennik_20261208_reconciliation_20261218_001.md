# Jogger current Polish MY26 cennik reconciliation — effective 2026-12-08

- Source data as of 2026-11-02; source `src_pl_jogger_price_my26_20261102`.
- Archived PDF SHA-256: `94324e97d00e825ed537b525052dacfc436b57984880585e087852411b65a5da`.
- Reviewed pages: 1, 2, 3 and 5. PDF already archived; no rerender or re-extraction.

## Current catalogue inventory

The cennik lists 13 priced configurations across Essential, Expression and Extreme: Eco-G 120 manual, Eco-G 120 automatic and Hybrid 155 automatic. Journey and TCe 110 are no longer in the current Polish catalogue. Essential seven-seat Eco-G 120 manual is also not priced and is retained as historical.

Two new Expression Eco-G 120 automatic configurations are now registered:

| Configuration | Gross price | Effective date |
|---|---:|---|
| Expression Eco-G 120 automatic, 5 seats | 88,950 PLN | 2026-12-08 |
| Expression Eco-G 120 automatic, 7 seats | 93,450 PLN | 2026-12-08 |

The other 11 catalogue price cells are reused; no duplicate price rows were created.

## Equipment matrix changes

| Feature | Essential | Expression | Extreme |
|---|---|---|---|
| Roof rails (generic) | Standard | Not available | Not available |
| Modular roof rails | Not available | Standard | Standard |
| Cargo cover | Standard on 5-seat; 7-seat not priced | Standard, 5- and 7-seat | Standard, 5- and 7-seat |
| Third-row opening window | 7-seat not priced | Not available on 7-seat | Standard on 7-seat |
| Fog lights | Not available | Not available | Standard |
| Folding side mirrors | Not available | Not available | Optional via DRIVE package |
| High-beam assist | Not available | Not available | Optional via DRIVE package |
| Heated steering wheel | Not available | Not available | Optional via WINTER package |

Additional current option mappings: Media Nav 10-inch / six speakers is optional on Expression and Extreme (1,600 PLN); heated front seats are optional on Expression (700 PLN) and included in the Extreme WINTER package (1,200 PLN); DRIVE package is optional on Extreme (1,400 PLN). A removable smartphone holder is standard on Extreme. The 7-inch digital instrument cluster is standard on Hybrid 155 Expression and Extreme.

The three equipment attributes `roof_rails`, `modular_roof_rails` and `cargo_cover` receive current-source observations across the 13 active configurations. Six seven-seat observations record third-row opening-window status. The two new Expression automatic configurations have now been completed against the current cennik source scope: 57 technical slots and 60 equipment attributes per configuration, with 113/114 technical slots and 119/120 equipment slots present; the remaining two slots are explicitly `not_applicable`. No gaps remain in that two-configuration completeness scope.

The bulk reconciliation added 151 current-cennik availability observations, 52 scalar technical values, two seat-count values, 18 value ranges and two catalogue price rows. It also registered two configurations, four source/configuration links and one canonical attribute (`third_row_opening_window`). The 151 availability observations include 94 records for the two newly introduced Expression automatic configurations and 57 further observations in the 13-configuration equipment reconciliation.

## Current configuration scope

- Eco-G 120 manual: Essential 5-seat; Expression 5/7-seat; Extreme 5/7-seat.
- Eco-G 120 automatic: Expression 5/7-seat; Extreme 5/7-seat.
- Hybrid 155 automatic: Expression 5/7-seat; Extreme 5/7-seat.

TCe 110, Journey and Essential 7-seat configurations are retained for historical source evidence but excluded from current Polish catalogue completeness.

## Remaining work

- Finish candidate-level reconciliation of the remaining current cennik page-2/3 equipment and option rows for the 13 active priced configurations. Reuse the 151 already imported availability rows and existing current-main observations; import only exact remaining gaps.
- The two new Expression Eco-G 120 automatic configurations are complete in their declared technical/equipment scope; do not repeat that work.
- Reuse the already reviewed page-5 technical table; do not repeat extraction.
- Use configurator evidence only for genuine gaps that the current cennik does not resolve; do not infer unavailability from omission.

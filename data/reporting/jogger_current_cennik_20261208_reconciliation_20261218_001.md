# Jogger current Polish MY26 cennik reconciliation — effective 2026-12-08

## Source identity and evidence boundary

- Current source: `src_pl_jogger_price_my26_20261208`.
- Official Dacia CDN PDF: https://cdn.group.renault.com/dac/pl/pdf/cenniki/jogger-price.pdf.asset.pdf/1796717679436.pdf
- Document/effective date: 2026-12-08.
- Repository evidence: `project/sources/jogger-my26-20261208-official-pdf-web-snapshot.json`.
- Snapshot SHA-256: `98fd515349057271fd05b0c8cc222e0557ca0198e1be6bce41d879c9e3e69cb3`.
- The snapshot hash is for the structured web-text evidence file, **not** the raw PDF binary. The original PDF binary is not yet archived in the repository; the official URL is retained.
- Current edition pages reviewed: 1, 3, 4 and 9.
- Technical values and dimensional ranges reuse the already archived 2026-11-02 cennik source `src_pl_jogger_price_my26_20261102`: page 5 explicitly dates its WLTP table to 2026-11-02, and the 18 existing ranges were already verified. No rerender or re-extraction was repeated.

## Current catalogue inventory

The 2026-12-08 cennik lists 13 priced current configurations across Essential, Expression and Extreme: Eco-G 120 manual, Eco-G 120 automatic and Hybrid 155 automatic. Journey and TCe 110 are no longer in the current Polish catalogue. Essential seven-seat Eco-G 120 manual is also not priced and is retained as historical.

Two Expression Eco-G 120 automatic configurations are explicitly priced in the current edition:

| Configuration | Gross price | Effective date |
|---|---:|---|
| Expression Eco-G 120 automatic, 5 seats | 88,950 PLN | 2026-12-08 |
| Expression Eco-G 120 automatic, 7 seats | 93,450 PLN | 2026-12-08 |

The other 11 catalogue price cells are reused; no duplicate price rows were created.

## Equipment and option reconciliation

| Feature | Essential | Expression | Extreme |
|---|---|---|---|
| Roof rails (generic) | Standard | Not available | Not available |
| Modular roof rails | Not available | Standard | Standard |
| Cargo cover | Standard on 5-seat; not available on 7-seat | Standard, 5- and 7-seat | Standard, 5- and 7-seat |
| Third-row opening window | Not available | Not available on 7-seat | Standard on 7-seat |
| Fog lights | Not available | Not available | Standard |
| Folding side mirrors | Not available | Not available | Optional via DRIVE package |
| High-beam assist | Not available | Not available | Optional via DRIVE package |
| Heated steering wheel | Not available | Not available | Optional via WINTER package |
| Automatic climate control | Not available | Standard | Standard |
| Electronic parking brake | Not available | Standard | Standard |
| Keyless Entry | Not available | Standard | Standard |
| Manual air conditioning | Standard | Standard | Not available |
| Heated front seats | Not available | Optional, 700 PLN | Component of WINTER package |
| Media Nav | Not available | Optional, 1,600 PLN | Optional, 1,600 PLN |

The Expression grade explicitly marks automatic climate control, electronic parking brake and Keyless Entry as standard. The source also separately prints manual air conditioning as standard for Expression; both air-conditioning rows are retained exactly as printed rather than imposing mutual exclusivity.

Commercial option mappings are now complete for the current 13-config catalogue:
- Existing mappings for the 11 previously listed active configurations are reused.
- Ten new current-source mappings cover the two Expression Eco-G 120 automatic configurations: special non-metallic paint (2,800 PLN), Media Nav (1,600 PLN), heated front seats (700 PLN), and explicit non-availability of WINTER and DRIVE packages.
- Six further mappings record heated front seats as a WINTER-package component on the six Extreme configurations; the printed `P` is not misrepresented as a standalone priced option.
- Metallic paint's 2,800/3,000 PLN price pair is not assigned to specific named colours/configurations; no speculative colour-price mapping is imported.

The 151 current-cennik availability observations split into 113 observations for the two new Expression automatic configurations (source 2026-12-08) and 38 observations for existing current configurations (source 2026-11-02). Of the 54 scalar values, two seat-count values are from the 2026-12-08 price table and 52 technical values are reused from the archived 2026-11-02 technical table. The 18 value ranges also reuse the prior verified source.

## New-configuration completeness

Both new Expression automatic configurations have complete declared scope:
- 57 technical slots and 60 equipment attributes per configuration.
- 113/114 technical slots present; one is explicitly not applicable.
- 119/120 equipment slots present; one is explicitly not applicable.
- Zero missing slots.

The 2026-12-08 cennik confirms standard status for automatic climate control, electronic parking brake and Keyless Entry on both new Expression automatic configurations. Their observations are dated 2026-12-08 and linked to the current source.

## Master-data additions in the current-cennik package

| Master entity | Added |
|---|---:|
| Availability observations | 151 |
| Scalar configuration values | 54 |
| Value ranges | 18 |
| Catalogue prices | 2 |
| Configurations | 2 |
| Source/configuration links added in this PR | 4 |
| Commercial item/configuration mappings | 16 |
| Canonical attributes | 1 |
| Source registry rows | 1 |
| Source/model links | 1 |
| Source/grade links | 3 |
| **Total** | **253** |

The 13 current source/configuration links are present in the repository; 11 pre-existing links are reused and the two new Expression automatic links are corrected to the 2026-12-08 source. The additional two brochure links remain separate.

## Current configuration scope

- Eco-G 120 manual: Essential 5-seat; Expression 5/7-seat; Extreme 5/7-seat.
- Eco-G 120 automatic: Expression 5/7-seat; Extreme 5/7-seat.
- Hybrid 155 automatic: Expression 5/7-seat; Extreme 5/7-seat.

TCe 110, Journey and Essential 7-seat configurations are retained for historical source evidence but excluded from current Polish catalogue completeness.

## Explicit non-imports

- Metallic paint: the source prints a two-price pair (2,800/3,000 PLN) without a reliable colour-to-price/configuration crosswalk.
- Pages 7–8: accessory catalogue and winter-wheel offers are not factory equipment and remain deferred to an accessory-level data contract.
- No configurator inference is used; omissions are not converted to unavailable states.

The current cennik page-1/3/4 catalogue, equipment and commercial option scope is complete for the 13 active priced configurations. Continue with the remaining brochure candidate reconciliation on pages 14–17; do not repeat this cennik work or re-extract the already reviewed technical table.

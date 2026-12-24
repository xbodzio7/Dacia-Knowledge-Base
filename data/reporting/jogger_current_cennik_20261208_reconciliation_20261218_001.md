# Jogger current Polish MY26 cennik reconciliation — effective 2026-12-08

Report ID: jogger_current_cennik_20261208_reconciliation_20261218_001
Generated: 2026-12-19T09:25:54.648Z
Analysed commit: d87dd4516e35fbda56297af1482cb5c4fd56e76f
Status: needs_review
Scope: Jogger MY26 current Polish cennik effective 2026-12-08: source identity, all nine page dispositions, exact catalogue prices, current grade equipment/commercial mappings, and technical/equipment completeness for the two new Expression Eco-G 120 automatic configurations. Pages 2–8 reuse text-identical 2026-11-02 evidence; four elasticity fuel slots remain explicitly unresolved.


## Source identity and evidence boundary

- Current source: `src_pl_jogger_price_my26_20261208`.
- Official Dacia CDN PDF: https://cdn.group.renault.com/dac/pl/pdf/cenniki/jogger-price.pdf.asset.pdf/1796717679436.pdf
- Document/effective date: 2026-12-08.
- Archived PDF: `PDF/Cenniki/DACIA JOGGER cennik MY26 20261208.pdf`.
- Raw PDF SHA-256: `80ec9c34596011521d115ce32345615fdd19902fb3b0541c88e7f7fef48824da`.
- File size: 2,119,765 bytes; 9 pages.
- Source capture: `data/source_intake/jogger_my26_20261208_capture.json`; checksum sidecar: `data/source_intake/jogger_my26_20261208.sha256`.
- Pages 1 and 9 are the only pages whose extracted text differs from the 2026-11-02 edition. Pages 2–8 are text-identical and are reused from the archived 2026-11-02 source without rerendering or re-extraction.
- The page-5 WLTP technical table explicitly states data as of 2026-11-02. Existing 52 technical scalar observations and 18 dimensional ranges remain attributed to `src_pl_jogger_price_my26_20261102`.

## Current catalogue inventory

The 2026-12-08 cennik lists 13 priced current configurations across Essential, Expression and Extreme: Eco-G 120 manual, Eco-G 120 automatic and Hybrid 155 automatic. Journey and TCe 110 are no longer in the current Polish catalogue. Essential seven-seat Eco-G 120 manual is also not priced and is retained as historical.

Two Expression Eco-G 120 automatic configurations are explicitly priced in the new page-1 matrix:

| Configuration | Gross price | Effective date |
|---|---:|---|
| Expression Eco-G 120 automatic, 5 seats | 88,950 PLN | 2026-12-08 |
| Expression Eco-G 120 automatic, 7 seats | 93,450 PLN | 2026-12-08 |

The other 11 catalogue price cells are unchanged across the 2026-10-01, 2026-11-02 and 2026-12-08 editions. Their existing master rows retain their original 2026-10-01 source attribution; the later editions confirm the same values. No duplicate price rows were created.

## Equipment and option reconciliation

The page-3/4 equipment and commercial matrices are text-identical to the already reviewed 2026-11-02 cennik. Their exact grade-level applicability is reused for the two newly priced Expression configurations.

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

Commercial option mappings are complete for the current 13-config catalogue:
- Existing mappings for the 11 previously listed active configurations are reused.
- Ten new current-source mappings cover the two Expression Eco-G 120 automatic configurations: special non-metallic paint (2,800 PLN), Media Nav (1,600 PLN), heated front seats (700 PLN), and explicit non-availability of WINTER and DRIVE packages.
- Six further mappings record heated front seats as a WINTER-package component on the six Extreme configurations; the printed `P` is not misrepresented as a standalone priced option.
- Metallic paint's 2,800/3,000 PLN price pair is not assigned to specific named colours/configurations; no speculative colour-price mapping is imported.

The 151 current-cennik availability observations split into 113 observations for the two new Expression automatic configurations (source 2026-12-08) and 38 observations for existing current configurations (source 2026-11-02). Of the 54 scalar values, two seat-count values are from the 2026-12-08 price table and 52 technical values are reused from the archived 2026-11-02 technical table. The 18 value ranges also reuse the prior verified source.

## New-configuration completeness

Both new Expression automatic configurations have complete declared scope:
- 57 technical slots and 60 equipment attributes per configuration.
- 109/114 technical slots present (96.46% of 113 applicable slots); one slot is explicitly not applicable.
- Four technical slots remain unresolved: 80–120 km/h elasticity for LPG and petrol on both five- and seven-seat Expression Eco-G 120 automatic configurations.
- 119/120 equipment slots present; one is explicitly not applicable; zero equipment gaps remain.
- The 2026-12-08 cennik does not state the four elasticity values. Values from the earlier Eco-G 100/manual brochure are not transferable to the Eco-G 120 automatic powertrain and must not be inherited.

The 2026-12-08 price matrix adds the two configurations and their exact prices. The unchanged grade-level equipment matrix supplies their equipment statuses; observations are dated 2026-12-08 and linked to the current source.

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

The 13 current source/configuration links are present in the repository; 11 pre-existing links are updated to the 2026-12-08 source and the two new Expression automatic links are added. The additional two brochure links remain separate.

## Current configuration scope

- Eco-G 120 manual: Essential 5-seat; Expression 5/7-seat; Extreme 5/7-seat.
- Eco-G 120 automatic: Expression 5/7-seat; Extreme 5/7-seat.
- Hybrid 155 automatic: Expression 5/7-seat; Extreme 5/7-seat.

TCe 110, Journey and Essential 7-seat configurations are retained for historical source evidence but excluded from current Polish catalogue completeness.

## Explicit non-imports

- Metallic paint: the source prints a two-price pair (2,800/3,000 PLN) without a reliable colour-to-price/configuration crosswalk.
- Pages 7–8: accessory catalogue and winter-wheel offers are not factory equipment and remain deferred to an accessory-level data contract.
- No configurator inference is used; omissions are not converted to unavailable states.

The current cennik page-1 catalogue update is complete for the 13 active priced configurations. Existing page-3/4 matrices, page-5 technical data and page-6 dimensions are reused from the previous edition where page hashes match. The four automatic-elasticity gaps remain explicit and unresolved. Continue only with the owner-directed current-cennik reconciliation across the six model families; do not process brochure or configurator candidates while the cennik-only scope remains active.

## Provenance-only master-data fingerprint refresh — 2026-12-19

The input fingerprint for `data/master/configuration_attribute_values.csv` was refreshed after 30 Striker-only observations were appended in the same repository change. Those observations are outside the Jogger configuration scope; no Jogger-specific values, prices, equipment states, completeness results or unresolved elasticity slots changed. The report remains current for its declared Jogger scope.

## Provenance refresh - 2026-12-23

The input fingerprint of `configuration_attribute_values.csv` was refreshed after 72 Bigster observations were added. No Jogger row changed and no Jogger finding was re-evaluated.

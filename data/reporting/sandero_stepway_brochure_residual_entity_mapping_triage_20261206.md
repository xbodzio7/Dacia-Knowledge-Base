# Sandero Stepway brochure — residual entity-mapping triage

- Review date: 2026-12-06
- Status: **triage complete; no import authorized**
- Source: `PDF/Broszury/DACIA SANDERO STEPWAY broszura 20260202.pdf`
- Source SHA-256: `800e6e6df78e55e9fd3ac270dd5df26447c82830c92ced112ee83c3b44595d48`
- Residual candidate report: `data/reporting/sandero_stepway_residual_candidate_dispositions_20261206.json`
- Visual review artifact: workflow run [#46523052813](https://github.com/xbodzio7/Dacia-Knowledge-Base/actions/runs/46523052813), artifact ID `15428921092` (expires 2026-12-14)

## Scope and result

This focused review covers the 14 page-12 colour/palette candidates and 40 page-16 accessory candidates already assigned by the 414-candidate residual disposition report. It also visually cross-checks the roof-rail and Media Nav Live conflicts on pages 13/18 and 15/19.

- Page 12: 14 candidates; seven literal brochure colour labels; the existing canonical attribute is `exterior_color` (attribute ID 354, string).
- Page 16: 40 candidates grouped into seven accessory products; the official Stepway accessory extract contains 99 entries but is based on a 2022-10-03 price list.
- No master-data changes, import specs, source registry changes or state transitions were made.

## Page 12 — colour palette

The brochure labels are Yellow Amber, White Glacier, Black Pearl, Grey Schist, Blue Iron, Beige Safari and Green Cedar. It provides no configuration-specific availability matrix or surcharge values.

The existing master already has the `exterior_color` attribute. The five canonical Stepway Eco-G 120 configurations currently carry only the `biel alpejska` base-colour observation. The 2026-11-02 price-list import spec contains no exterior-colour field or these brochure colour labels.

Separate exact-state configurator evidence from 2026-09-16 records four Stepway Eco-G 120 states (Essential manual, Expression manual/automatic, Extreme manual). However, the four batch-006 configuration identifiers omit the canonical `_iii` segment used in the master configuration registry. No approved alias mapping was found. The Extreme automatic Eco-G 120 state is also absent. Three TCe 110 manual states exist in batch 007, but they must not be projected to Eco-G 120.

Therefore the palette is mapped to the existing attribute at attribute level only. Preserve the literal brochure labels; do not normalize Glacier to `biel alpejska` or Pearl to `czarna perła` without explicit identity evidence. Do not infer per-grade availability or historical surcharges from the brochure. No import.

## Page 16 — accessory identity candidates

The following matches are product-identity leads only, not confirmation of 2026 compatibility or current availability.

| Brochure product | 2022 Stepway catalogue candidate | Result |
|---|---|---|
| Stopnie boczne | `Stopnie boczne`, PN `961009130R` | Exact name candidate; MY26 fitment unproven |
| Tool-free removable towbar | Towbar crossbar PN `8201734166`, bolt kit PN `8201734167`, wiring components | Components only; no confirmed complete assembly match |
| Dacia Aero Cargo Box and bicycle platform | None | No exact match; roof boxes/bike racks are not equivalent |
| Crossbars for fixed roof rails | `Poprzeczki dachowe montowane na relingach`, PN `8201733998` | Similar name; exact fixed-rail compatibility unproven |
| Roof bicycle carrier | `Bagażnik rowerowy Peruzzo - montowany na poprzeczki dachowe`, PN `7711949992` | Similar product; exact identity/fitment unproven |
| Raised-edge rubber mats and Stepway sill trims | Sandero rubber mats PN `749M62947R`; Stepway front sill trims PN `7711945454` / `7711945459`; Stepway textile mats are separate products | Partial component candidates; no proof Sandero rubber mats fit Stepway |
| Boot liner and stainless-steel boot-sill strip | Stepway boot liner PN `688102602R`; boot-sill strip PN `8201736348` | Functional candidates; stainless-steel material and exact identity unconfirmed |

The accessory extract explicitly forbids inferred compatibility, cross-model transfer and inferred price updates. Its printed prices are historical (2022), not current 2026 prices. The catalogue must not be used to assign a MY26 fitment or price without exact evidence.

## Cross-page conflicts retained

### Roof rails — pages 13 and 18

- Page 13 Essential summary says **black modular roof rails**.
- Page 18 has two distinct rows: plain roof rails are standard only for Essential; modular Megalith-grey rails are standard only for Expression and Extreme.

Keep the contradiction visible. Do not merge the two attributes or import the summary wording.

### Media Nav Live — pages 15 and 19

- Page 15 Extreme summary lists a **Media Nav Live navigation package** under optional equipment.
- Page 19 detailed matrix marks Media Nav Live as standard for Extreme and unavailable for Essential/Expression.

Keep the conflict unresolved. Do not infer a package price or rewrite the detailed matrix.

## Next action

After PR #997 is merged with explicit owner authorization, continue the canonical Sandero Stepway brochure source-to-master reconciliation. First resolve or formally retain the colour-state alias/missing-state gaps and the accessory identity/compatibility limits. Then reconcile the two cross-page conflicts against the exact archived 2026-11-02 cennik and existing evidence. Do not import unresolved facts.

## Provenance and review deferral

**Review status: needs review.** This legacy triage predates fingerprinted report provenance, so no original input fingerprints or analysed commit were recorded. The source-to-master values changed after this review. Retain the findings as historical navigation only; re-review the affected conclusions before treating this report as current.

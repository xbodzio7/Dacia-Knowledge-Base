# Jogger brochure USB port and residual reconciliation — pages 14–18, 22–23

- Report ID: `jogger_brochure_pages14_18_22_23_reconciliation_20261218_002`
- Source: `PDF/Broszury/DACIA JOGGER broszura 20251217.pdf` (`eb4d44436c314d7e38d018af68e7475f03122a27f1e3f30e768f60432d338dd6`)
- Reviewed: 2026-12-18
- Candidate ledger: `data/reporting/official_dacia_pdf_candidate_ledger.json`
- Candidates reviewed in this checkpoint: 221 (pages 14–17: 134; page 18: 34; page 22: 36; page 23: 17)
- New master records: **22** — canonical `usb_ports_count`: Essential=1; Expression=3; Extreme=3; Journey=3, for all exact configurations.
- Page 18 accessories and page 23 disclaimer excluded; page 22 dimensions/cargo already covered.
- No PDF re-rendering or re-extraction.

## Exact USB-C mapping

| Trim | Source page | USB-C sockets | Configurations |
|---|---:|---:|---:|
| Essential | 14 | 1 | 2 |
| Expression | 15 | 3 | 6 |
| Extreme | 16 | 3 | 8 |
| Journey | 17 | 3 | 6 |

Optional Media Nav Live descriptions repeat the three-port count; they do not represent additional sockets. The canonical `usb_ports_count` attribute was reused. All 22 configuration rows are linked to the brochure source. Current and historical Jogger completeness scopes were synchronized to this source-backed slot.

## Resume boundary

Pages 1–12 are already closed as non-import except repeated cargo mentions already covered; page 13 reuses the existing colour review; pages 19–21 reuse existing reviews/imports; page 22 is already reconciled; page 23 is legal/navigation; page 18 is accessory-level. Continue the unresolved exact equipment crosswalk on pages 14–17 only. Do not rerender or repeat completed analysis.


## Wireless charging — pages 14–17

A single source-bounded batch adds 22 availability observations for the canonical `wireless_charging` attribute:

| Grade | Source page | Configurations | Status | New rows |
|---|---:|---:|---|---:|
| Essential | 14 | 2 | `unknown` | 2 |
| Expression | 15 | 6 | `unknown` | 6 |
| Extreme | 16 | 8 | `standard` | 8 |
| Journey | 17 | 6 | `standard` | 6 |
| **Total** | | **22** | **14 standard / 8 unknown** | **22** |

The brochure explicitly lists wireless charging for Extreme and Journey. It does not state it in the Essential or Expression lists; omission is not evidence of unavailability, so those configurations remain `unknown`. No `not_available` status was inferred. The two retained candidate anchors are `afc700112fd56420d40f1d1d6b02a149e312a4c4e5253e445bf376efb402f61f` (page 16) and `ff842135e08ddba1bbc2e6a2bcfc999de9a740955cc0c2cef553d098ae2f6aa1` (page 17).

IDs 11099–11120; source `src_pl_jogger_brochure_20251217`; observation date 2025-12-17. No PDF rerender or re-extraction.


## Additional page 14–17 bulk imports

The residual crosswalk identified three further source-backed data points and added them in one batch:

| Attribute | Applicability | New records | Disposition |
|---|---|---:|---|
| `front_12v_socket` | All 22 configurations | 22 availability rows | Standard; distinct from `boot_12v_socket`. |
| `cargo_cover` | All 22 configurations | 22 availability rows | 11 standard (five-seat), 3 optional (Expression seven-seat), 1 explicitly not available (Essential seven-seat), 7 unknown (Extreme/Journey seven-seat; no inference). |
| `third_row_folding` | 11 seven-seat configurations | 11 technical values | Two independently folding and removable third-row seats; the 11 five-seat configurations are explicitly not applicable. |

The front socket required a new canonical boolean attribute, `front_12v_socket`, because `boot_12v_socket` is specifically the luggage-compartment socket. `third_row_folding` reused its existing canonical string attribute. All 44 availability rows and 11 scalar values have source/configuration links and duplicate checks.

### Deliberate non-imports

- Page 14 names YouClip mounting points but gives no numeric count; the integer `youclip_mount_points` attribute remains unpopulated.
- Pages 16–17 mention a removable/detachable phone holder, but do not explicitly identify it as the YouClip-compatible holder. No speculative mapping to `youclip_phone_holder` was made.
- The 189 candidate records across pages 14–17 have not all been exhausted. This package resolves only the listed facts; remaining candidates stay open for bulk reconciliation.

Cumulative retained page-14–18/22–23 reconciliation: 99 master observation rows (84 source-confirmed facts and 15 reviewed unknown states), including the earlier 22 USB-C values. The current PR adds 77 observation rows plus one new canonical attribute. No PDF rerender or re-extraction.


## Spare wheel and jack — pages 14–17

The optional-equipment lists on all four grade pages state **spare wheel + jack**. The footnote states that the spare wheel replaces the tyre repair kit. Added 22 `spare_wheel_type` availability observations with status `optional`, one for every active Jogger configuration. The source does not identify the spare-wheel type, so no scalar type value was inferred.

Candidate anchors: page 14 `75ddd3fbd9973a84002e5a079f5596cfeb89067669e98f1de533eea52d50a9cd`; page 15 `9b96f908d12f14405b988cb0898dbcc28f7317f8f64f2540dfedd7c801dfadb5`; page 16 `b47a5b67180d17f74e201690bf0de2b4d4fffe12c24e4b4434864e80f1106857`; page 17 `69c57cf7f149f9ab5ecaf9a0fe007276da4893acbcb1e9249c0cf29d97bb95f5`.

The cumulative retained reconciliation now contains 121 observation rows: 106 source-confirmed facts and 15 reviewed unknown states. The current PR adds 99 observation rows plus one canonical attribute. The 189-candidate page 14–17 ledger remains partially reconciled; do not mark it complete.


## Roof rails — pages 14–15

- `roof_rails`: 22 standard availability observations. Page 14 lists roof rails in Essential; the base feature carries forward to Expression, Extreme and Journey.
- `modular_roof_rails`: 20 standard observations for Expression, Extreme and Journey. Page 15 explicitly lists modular roof rails in Expression; Extreme and Journey inherit the grade equipment. The two Essential configurations are `unknown`, because page 14 says only generic roof rails and does not establish that they are modular.

No unsupported `not_available` status was inferred for Essential. Candidate anchors: page 14 `b035eced5cd2f5f79473ecaf0a58004b8d53ba42e3f4eb67880093abaf8fcc56`; page 15 `ab9757a043a65c047df31a681d206a00843c8537fce51dfdbe17d2cadb077069`.

The cumulative page reconciliation now contains 165 observation rows: 148 source-confirmed facts and 17 reviewed unknown states. The current PR adds 143 observation rows plus one canonical attribute. The 189-candidate page 14–17 ledger remains partially reconciled.

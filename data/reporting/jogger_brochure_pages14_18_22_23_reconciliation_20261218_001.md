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

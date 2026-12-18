# Jogger 2025-12-17 brochure and current configurator residual reconciliation — checkpoint

Report ID: `jogger_brochure_residual_reconciliation_20261218_001`  
Generated: `2026-12-18T14:28:14.517Z`  
Analysed base commit: `6dee85bfb9fba31c39cf5123cbe1649a54ebb14d`  
Status: `needs_review`  
Scope: Jogger brochure and configurator residual reconciliation checkpoint

**Report:** `jogger_brochure_residual_reconciliation_20261218_001`  
**Status:** in progress; durable scope reduction and source-backed residual imports  
**Sources:** `src_pl_jogger_brochure_20251217` (brochure SHA-256 `eb4d44436c314d7e38d018af68e7475f03122a27f1e3f30e768f60432d338dd6`); 22 retained 2026-08-09 Jogger configurator PDFs.

## Candidate inventory

The retained brochure ledger contains 817 candidates. Pages 19–21 account for 279 candidates already reviewed in earlier reports and imports. The remaining 538 candidates are not 538 missing values.

| Scope | Candidates | Disposition |
|---|---:|---|
| Pages 1–12 | 246 | Narrative/navigation closed as non-import; repeated 1819 dm³ cargo statements already covered |
| Page 13 | 16 | Reuse existing colour review; no new mapping justified |
| Pages 14–17 | 189 | Two confirmed gaps imported; remaining feature rows still require a fact-by-fact crosswalk |
| Page 18 | 34 | Accessory-level facts deferred from vehicle configuration imports |
| Page 22 | 36 | Existing visual review and 242 dimension observations reused |
| Page 23 | 17 | Legal/publication/navigation material closed as non-import |
| Pages 19–21 | 279 | Previously reviewed; excluded from repeat work |

## Findings

- Repeated **1819 dm³** maximum-boot-capacity statements on pages 2 and 8 are already covered by the existing cargo import. No duplicate import.
- Page 13's seven named colours, finish notes and Essential restrictions are documented in the existing colour review. The current 2026-11-02 cennik does not provide an exact named-colour/grade mapping for the metallic price pair.
- Pages 14–17 contain 189 equipment candidates. The first confirmed gap was **electric power steering** (`steering_type`) for all 22 exact Jogger configurations, using the Essential base list on brochure page 14 and explicit grade inheritance on pages 15–17. The 22 observations (IDs 9075–9096) were merged in PR #1146 as main commit `6dee85bfb9fba31c39cf5123cbe1649a54ebb14d`.
- A second confirmed gap was **emergency brake assist** (`emergency_brake_assist`). All 22 retained current configurator PDF page-4 ledger entries explicitly state `wspomaganie nagłego hamowania (AFU)` and separately list `AEBS07`. Added canonical boolean attribute ID 426, read-legacy-only aliases `afu`, `eba`, `brake_assist`, and 22 standard availability observations IDs 11099–11120 dated 2026-08-09. Existing `automatic_emergency_braking` observations remain separate and unchanged.
- The current 2026-11-02 cennik page 4 was recovered from existing workflow run #44948446147, artifact #14725010364 (`page-text/new-04.txt`); no PDF extraction or rendering was repeated. Page-text SHA-256: `ef1722244bcc44b17639c37750d6a94f0b923b37b83bc26ab191306ca616deb1`; render SHA-256: `820732a1720b2fbbf7df8d7818cc56b25d0656ae03e7b1e4fa9b1cce8ae83a7a`. The cennik confirms electric power steering for Essential, Expression and Extreme, but has no AFU/EBA statement; Journey is not a grade column in that cennik.
- Multimedia deferrals are explicit: the cennik's 1/1/2 USB counts refer to the multimedia system, not confirmed total vehicle USB ports, so they are not imported into `usb_ports_count`. The current cennik states smartphone screen replication via USB only, while the older brochure mentions USB and Wi-Fi; do not import wireless capability until a current source resolves the conflict. Existing `speaker_count` and `infotainment_screen_size` observations were reused without duplication.
- The eight current/historical Jogger completeness specifications now include `emergency_brake_assist`; the four current reporting-scope tests update equipment denominators, section coverage and pairwise comparison counts.
- Page 18's 310 L Aero Cargo Box is accessory capacity, not boot capacity. Its 1,200 kg trailer statement cannot be generalized: current configuration-linked observations distinguish 1,000 kg for Hybrid 155 from 1,200 kg for other powertrains. The 80 kg vertical load describes the tow-hitch accessory; exact vehicle-configuration applicability is not established. Neither value is projected across all Jogger configurations.
- Page 22's 11 dimension attributes across 22 configurations and 242 scalar observations already have a visual semantic review and import. No rerender or re-extraction.
- Pages 19–21 remain excluded because their earlier reviews, receipts and imports are retained.

## Current cennik priority

The 2026-11-02 Jogger MY26 cennik has an existing nine-page review. Its page-4 text was recovered from the retained workflow artifact rather than re-extracted. The cennik corroborates electric power steering for three grades, but does not state AFU/EBA. The current configurator PDFs are therefore used only for the missing AFU/EBA safety feature, with exact page-4 source evidence. USB-port and wireless-mirroring ambiguities remain deferred.

## Result and next action

- New master records across the Jogger checkpoint: **48** (22 steering values, 1 canonical attribute, 3 read-only aliases and 22 availability records).
- Duplicate import avoided: **1** (1819 dm³).
- PDF extraction/rendering repeated: **no**.
- Current baseline: **2,120 tests**, **24,338 master rows**, **9,065 configuration values**, **11,120 availability records**, **419 attributes** and **30 categories**.
- Next: continue the fact-by-fact crosswalk of remaining equipment lines on pages 14–17 against current cennik and retained configurator evidence; import only exact confirmed gaps. Keep page-18 accessory specifications and unresolved multimedia semantics out of vehicle-level data.

All input report and import paths are retained in the JSON checkpoint so the same comparisons can resume without repeating extraction or prior page reviews.

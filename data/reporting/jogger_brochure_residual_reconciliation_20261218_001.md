# Jogger 2025-12-17 brochure residual reconciliation — checkpoint

Report ID: jogger_brochure_residual_reconciliation_20261218_001  
Generated: 2026-12-18T14:15:00+01:00  
Analysed commit: 46ddb0e18c63042f0e24369ea2003b70df8b97d8  
Status: needs_review  
Scope: Checkpoint reconciliation of the retained Jogger brochure candidate ledger against existing page reviews, current Jogger MY26 cennik evidence and current master coverage; no PDF extraction or rendering.

**Report:** `jogger_brochure_residual_reconciliation_20261218_001`  
**Status:** in progress; durable scope reduction  
**Source:** `src_pl_jogger_brochure_20251217` — SHA-256 `eb4d44436c314d7e38d018af68e7475f03122a27f1e3f30e768f60432d338dd6`

## Candidate inventory

The retained ledger contains 817 candidates. Pages 19–21 account for 279 candidates already reviewed in earlier reports and imports. The remaining 538 candidates are not 538 missing values.

| Scope | Candidates | Disposition |
|---|---:|---|
| Pages 1–12 | 246 | Narrative/navigation closed as non-import; repeated 1819 dm³ cargo statements already covered |
| Page 13 | 16 | Reuse existing colour review; no new mapping justified |
| Pages 14–17 | 189 | Equipment rows still require a fact-by-fact crosswalk |
| Page 18 | 34 | Accessory-level facts deferred from vehicle configuration imports |
| Page 22 | 36 | Existing visual review and 242 dimension observations reused |
| Page 23 | 17 | Legal/publication/navigation material closed as non-import |
| Pages 19–21 | 279 | Previously reviewed; excluded from repeat work |

## Findings

- Repeated **1819 dm³** maximum-boot-capacity statements on pages 2 and 8 are already covered by the existing cargo import. No duplicate import.
- Page 13's seven named colours, finish notes and Essential restrictions are documented in the existing colour review. The current 2026-11-02 cennik does not provide an exact named-colour/grade mapping for the metallic price pair.
- Pages 14–17 contain 189 equipment candidates. A source-backed gap was confirmed and imported: **electric power steering** (`steering_type`) for all 22 exact Jogger configurations, using the Essential base list on page 14 and the explicit grade inheritance on pages 15–17. The import is 22 dated observations (IDs 9075–9096). Current Jogger master coverage includes 2,070 availability rows across 67 attribute groups and 2,674 configuration-value rows across 93 attributes after this import. All four current and four historical Jogger completeness specifications and their regression denominators were synchronized; generated documentation counters now reflect 2,118 tests, 24,312 master rows and 9,065 configuration values. These totals are a coverage baseline, not proof every remaining brochure line is mapped; row-level reconciliation continues.
- Page 18's 310 L Aero Cargo Box is accessory capacity, not boot capacity. Its 1,200 kg trailer statement cannot be generalized: current configuration-linked observations distinguish 1,000 kg for Hybrid 155 from 1,200 kg for other powertrains. The 80 kg vertical load describes the tow-hitch accessory; exact vehicle-configuration applicability is not established. Neither value is projected across all Jogger configurations.
- Page 22's 11 dimension attributes across 22 configurations and 242 scalar observations already have a visual semantic review and import. No rerender or re-extraction.
- Pages 19–21 remain excluded because their earlier reviews, receipts and imports are retained.

## Current cennik priority

The 2026-11-02 Jogger MY26 cennik has an existing nine-page review. Catalogue prices match the 2026-10-01 edition; its technical table is dated 2026-10-01. Existing technical and commercial evidence is reused. No configurator was used in this reconciliation.

## Result and next action

- New master records in this checkpoint: **22** (electric power steering).
- Duplicate import avoided: **1** (1819 dm³).
- PDF extraction/rendering repeated: **no**.
- Next: continue the fact-by-fact crosswalk of the remaining equipment lines on pages 14–17 against current configuration evidence and canonical attributes; import only exact confirmed gaps. Keep page-18 accessory specifications out of vehicle-level configuration data unless exact applicability and a suitable data contract are established.

All input report and import paths are retained in the JSON checkpoint so the same comparisons can resume without repeating extraction or prior page reviews.

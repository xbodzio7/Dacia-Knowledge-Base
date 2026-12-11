# Duster Mini 4×4 multimedia import — 2026-12-11

## Package identity

- Package ID: `duster_mini_speaker_count_import_20261211_001`
- Type: source-backed configuration-value and availability import
- Status: complete in PR #1043; merge gated by all six required checks
- Pull request: #1043
- Source: `src_pl_duster_mini_brochure_20251020`
- Source archive: `PDF/Broszury/DACIA DUSTER mini broszura 20251020.pdf`
- SHA-256: `84040b64bd67391cce4a99ada3021b0ad1a493f9430a666783e4632dd6ce85e8`
- Evidence pages: 15 (previously reviewed Expression), 16 (newly reviewed Journey), 17 (previously reviewed Extreme)

## Imported data

Six scalar observations (IDs 9039–9044):
- Expression and Extreme 4×4 configurations: four-speaker standard Media Display (existing package import).
- Journey Mild Hybrid 130 4×4: six-speaker Media Nav Live and 10-inch touchscreen (new page-16 import).
- Existing Journey Hybrid-G 150 4×4 speaker-count and screen-size observations from the later saved configurator PDF were retained; no duplicate was created.

Seven availability cells (IDs 11092–11098), all from page 16:
- Journey Mild Hybrid 130 4×4: touchscreen, wireless smartphone replication, driver lumbar adjustment, folding side mirrors and YouClip phone holder are standard.
- Journey Mild Hybrid 130 4×4: adaptive cruise control is not available; the printed footnote restricts it to 155 hybrid and 150 hybrid-G 4×4 versions.
- Journey Hybrid-G 150 4×4: wireless smartphone replication is standard.

The source/configuration links already existed. No configuration identity or attribute was created, no existing observation was overwritten, and no value was projected across trims or powertrains.

## Completeness

The source-specific Duster Mini brochure speaker-count coverage is now 6/6 across the six 4×4 configurations. The existing Mild Hybrid 130 and Hybrid-G 150 completeness files remain price-list scopes and are intentionally unchanged; brochure-origin speaker-count values are tracked in this package report rather than mixed into price-list technical slots.

The Journey 10-inch screen-size observation and seven availability cells are source-backed, but no broader screen-size or equipment completeness claim is made beyond the exact slots already represented by the scope contracts.

## Validation and close-out

- Four original page-15/17 speaker-count records are reused without re-extraction or repeat review.
- Page 16 was reviewed independently and supplies the Journey-specific evidence.
- Two Journey scalar import specs and one availability import spec are registered.
- Focused regression tests cover the scalar specs, exact source/configuration links and seven availability records.
- Generated baseline counters are not hand-edited. Run Baseline Repair from `main` with `pr_number=1043`; merge only after all six required checks pass on the final exact head and the branch is zero commits behind `main`.

## Next package

Regenerate the canonical portfolio missing-data backlog after this import. The existing pre-import report remains `needs_review`; do not present its older counts as current and do not reopen the eight exhausted source-gap groups.

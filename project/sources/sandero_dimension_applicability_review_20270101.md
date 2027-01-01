# Sandero MY26 dimension evidence applicability review — 2027-01-01

## Decision

**Do not import the retained 2026-08-11 page-6 dimensions into configuration-level master observations at this stage.** The review is complete as an evidence-boundary decision, not as a data import.

## Evidence reconciled

- The fully reviewed 2026-08-11 Polish MY26 cennik extract contains two separate model-level dimension diagrams: Sandero and Sandero Stepway, with 14 measurements in each.
- Eleven measurements have one-to-one mappings to existing canonical attributes: `overall_length`, `wheelbase`, `ground_clearance`, `overall_height`, `height_with_tailgate_open`, `overall_width`, `overall_width_with_mirrors`, `front_track`, `rear_track`, `front_overhang` and `rear_overhang`.
- Three interior callouts remain without a semantically matching canonical attribute: front interior width (1408 mm), rear interior width (1406 mm) and cargo-compartment interior width (1026 mm). They must not be collapsed into the single generic `interior_width` attribute.
- The August extract's source-to-configuration registry links establish that the cennik documents the listed Sandero and Stepway configurations. They do not provide dimension-specific configuration applicability. The extract explicitly states: no cross-grade, cross-powertrain, cross-model-year or absence inference.
- The later 2026-11-02 cennik explicitly records ten Sandero dimensions for the two Sandero Hybrid 155 configurations. It does not provide Stepway dimension slots. Its Sandero front overhang is 833 mm, while the August diagram records 835 mm. Both dated observations must remain distinct.

## Applicability conclusion

The August diagrams are model-level evidence, not explicit per-grade/per-powertrain observations. The general document-to-configuration links do not override the extract's explicit no-cross-grade/no-cross-powertrain inference rule. Therefore:
- do not transfer the August Sandero diagram values to the Sandero Hybrid 155 configurations;
- do not transfer the August Stepway diagram values to the Stepway Hybrid 155 configurations;
- do not propagate either diagram to other grades or powertrains;
- do not overwrite the November 2026 Sandero front-overhang value;
- retain the three unmapped interior callouts without creating new attributes or lossy mappings.

The ten November Sandero dimensions already recorded for Sandero Hybrid 155 Expression and Journey remain the applicable configuration-level observations from that dated source. The August 835 mm front-overhang observation remains a separate source fact whose exact configuration applicability is not established.

## Master-data impact

No master-data rows, source registrations, source-to-configuration mappings, attributes, configurations, analytical report counts or comparator values are changed by this review. No PDF was re-rendered, OCRed or re-extracted. All retained source evidence remains available for a future official document that explicitly establishes the missing applicability.

## Next audit step

Resume the portfolio audit for the remaining 27 technical slots and 10 unique equipment gaps in the 86 source-scoped active configurations. Choose evidence by fact type and temporal target; reuse existing captures and do not repeat exhausted cennik/PDF extraction. Keep version 1.22.0 paused.

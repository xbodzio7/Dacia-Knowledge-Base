# Product Completion Standard

Last updated: 2026-12-24

## Definition of done

DKB is ready for a stable public product release when all of the following are true:

1. **Portfolio coverage:** every in-scope current Polish Dacia model family and active purchasable configuration is represented, or explicitly marked as not covered with a reason.
2. **Current catalogue prices:** every in-scope configuration has a source-backed catalogue price and effective date from the latest available official Polish price list, or an explicit unresolved status. Promotions and financing benefits are not silently mixed with catalogue prices.
3. **Purchase-critical technical data:** the agreed core technical fields (powertrain/fuel, transmission, power, torque, consumption, CO2, dimensions, mass, boot capacity and performance where published) are source-backed or explicitly marked not_stated, not_available, out_of_scope or needs_review as appropriate.
4. **Equipment coverage:** source-backed standard, optional and unavailable equipment is represented for each in-scope configuration where the source provides it. Missing source statements are never converted to not_available.
5. **Evidence and freshness:** every imported observation has traceable source identity, page/section and source date; source file hashes are retained. Data products expose their snapshot date and source/effective dates.
6. **No silent gaps or duplicates:** unresolved items are visible; duplicate semantic attributes and duplicate configuration observations are detected and resolved or explicitly documented.
7. **Usable consumer output:** a non-technical buyer can open a published shortlist in a browser without installing Python, see its data snapshot date, filter configurations and compare the selected vehicles.
8. **Reproducibility:** automated validation passes on the exact release commit, offline artifacts verify against their manifest and checksums, and the release notes identify material changes and known limitations.
9. **Rights review:** public artifacts contain only original project materials or third-party assets with a recorded redistribution basis.

## Scope freeze while closing the product

Until the above criteria are met, prioritize data completion, evidence reconciliation, data quality, consumer usability and release readiness. New general-purpose tools or features are out of scope unless they directly remove a demonstrated blocker to one of these criteria or prevent recurrence of a material data-integrity failure.

## Source priority and reuse

- Use the latest official Polish cennik for current catalogue prices and cennik-derived facts.
- Reuse already validated page text, visual review, extraction receipts and import evidence. Never rerender or re-extract a page merely to repeat a completed step.
- Use brochures only for fields not covered by the current cennik when the brochure is the appropriate authoritative source.
- Use the configurator only for genuinely missing facts when no suitable official document is available; do not infer surcharges, paint prices or availability from navigation tabs.
- Preserve explicit semantic deferrals as unresolved. Do not create attributes or enum mappings merely to force an import.

## Update cadence

- Reconcile the current portfolio whenever a new official Polish price list is published.
- Refresh the buyer-facing shortlist and its visible data date after each accepted current-price-list update.
- Run the full release validation before publishing a versioned offline product.
- Keep historical price lists as historical evidence; they must not block current-source completion.

## Progress reporting

The canonical progress record is project/state.json. It must state the current milestone, current package, verified completion, outstanding blockers, next executable action and current data-product snapshot. Update it in the same change that materially changes project status. Do not copy stale counts or claim completion based only on a tool, workflow or PR being created.

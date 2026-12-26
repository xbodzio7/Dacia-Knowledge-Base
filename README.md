# Dacia Knowledge Base

**Porównywarka dla kupujących:** strona przeglądarkowa jest przygotowana w `docs/index.html`; publikacja GitHub Pages nastąpi po zakończeniu audytu danych.

**Dacia Knowledge Base (DKB)** is an evidence-backed, open-source reference dataset and toolkit for comparing Dacia vehicle models and configurations. It stores normalized vehicle, equipment, technical and catalogue-price observations in CSV files, with source dates and provenance.

> **Data freshness:** the latest verified public offline release currently documented here is **v1.20.0**, built from a **2026-10-01** data snapshot. It is not a statement of today's prices or current dealer availability. Check the release date and each observation's source/effective date before making a purchase decision.

## What you can do

1. **Compare vehicle configurations** — filter by model, powertrain, transmission, price and equipment; inspect evidence-backed differences and known gaps.
2. **Use the offline data product** — download a versioned package with a browser shortlist, comparison views, workbook, manifest and checksums; use it without installing Python after extraction.
3. **Inspect and validate the source data** — explore normalized CSV tables, source provenance, completeness reports and automated quality checks.

## Quick start

### Use the latest documented offline release

The package currently declares Python 3.10 as its compatibility floor, but that runtime reached end of life in October 2026. Use Python 3.14 for new environments; see the [runtime support policy](project/guides/python-runtime-support.md).

```bash
python tools/dkb.py data-product-release-download --version 1.20.0 --output-directory ../dkb-data-products-v1.20.0
```

Open the generated index.html in a browser. It links to the offline shortlist, model/range navigation and comparison workbook.

Verify an existing workspace without network access:

```bash
python tools/dkb.py data-product-workspace-verify --workspace-directory ../dkb-data-products-v1.20.0
```

### Filter configurations from a repository checkout

```bash
python tools/dkb.py configuration-shortlist --model SANDERO --html shortlist.html
```

Use python tools/dkb.py --help for the supported command catalogue. Commands that modify master data are separately controlled; ordinary analysis and validation do not publish data.

## Data principles

- CSV files under data/master/ are the canonical normalized dataset.
- Observations retain source identity, source date/effective date and provenance where available.
- A missing observation is not the same as a source explicitly stating that an item is unavailable.
- Prices are dated catalogue observations, not guarantees of a current offer.
- Unclear or unmappable source facts remain unresolved; the project does not infer values to fill gaps.
- Protected imports require a validated package and explicit approval. CI checks do not authorize a master-data write.

## Repository map

| Path | Purpose |
| --- | --- |
| data/master/ | Canonical CSV data and controlled vocabularies |
| data/source_intake/, PDF/ | Registered source evidence and retained source documents |
| tools/ | Unified CLI, importers, validators and reporting tools |
| tests/ | Automated tests and data-contract checks |
| project/ | Canonical project state, decisions, standards and operating guides |
| reports/, data/reporting/ | Generated reports and evidence-based gap analysis |
| .github/workflows/ | CI, package generation and protected automation |

## Documentation

- [Project entry point](project/START_HERE.md)
- [Data product consumer guide](project/guides/data-product-consumer-guide.md)
- [Python runtime support policy](project/guides/python-runtime-support.md)
- [Product completion criteria and release policy](project/PRODUCT_COMPLETION_STANDARD.md)
- [Third-party source-material rights](project/SOURCE_MATERIAL_RIGHTS.md)
- [Changelog](CHANGELOG.md)
- [Canonical project state](project/state.json)

## License and source-material rights

The MIT License applies to the project's original software and documentation only. It does **not** grant rights to Dacia/Renault trademarks, logos, photographs, brochures, price lists, PDFs or other third-party source materials. Their ownership and permitted use remain with the respective rights holders. See [Source Material Rights](project/SOURCE_MATERIAL_RIGHTS.md) before redistributing source files or media.

## Project status

DKB is an actively maintained data project, not a certified vehicle specification or a live dealer-price service. Completion is measured against the explicit product criteria in [PRODUCT_COMPLETION_STANDARD.md](project/PRODUCT_COMPLETION_STANDARD.md), not by the number of tools or commits. The canonical, changing project state is maintained in [project/state.json](project/state.json).

<!-- dkb:documentation-baseline:readme:start -->
Zweryfikowany model obejmuje 2217 testów, 49 pliki CSV, 24918 rekordów
danych, 51 relacje między tabelami, 9318 wartości konfiguracji, 278 skalarnych specyfikacji importu, 490 zakresów konfiguracji i 28
specyfikacji zakresów oraz 11387 rekordów dostępności wyposażenia.
Katalog zawiera 422 kanonicznych atrybutów i 30 kategorii atrybutów. Baza
SQLite obejmuje 49 tabele i 24918 rekordów, pozostaje zgodna z CSV, a wszystkie
źródłowe pliki CSV są zapisane jako UTF-8.
<!-- dkb:documentation-baseline:readme:end -->

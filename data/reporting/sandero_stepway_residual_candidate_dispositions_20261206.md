# Sandero Stepway — residual brochure candidate dispositions

- Review date: 2026-12-06
- Status: complete candidate-level disposition; **not an import authorization**
- Source: `PDF/Broszury/DACIA SANDERO STEPWAY broszura 20260202.pdf`
- Source SHA-256: `800e6e6df78e55e9fd3ac270dd5df26447c82830c92ced112ee83c3b44595d48`
- Candidate ledger: `data/reporting/official_dacia_pdf_candidate_ledger.json` (blob 5214f1323e2d3be2a2acde949145e13b9b8bb552)
- Page-20 crosswalk: `data/reporting/sandero_stepway_page20_exterior_dimension_semantic_crosswalk_import_20261126.json` (blob c7d58ce26f630b88012c798f40d6bfaba0fd873d)
- Existing generic candidate review: `data/reporting/verified_pdf_candidate_ledger_review.json` (blob 4dc70a241f0a99f5ccd3cc3dcc8bb139b5217c88)
- Source inventory: `data/reporting/sandero_stepway_full_brochure_inventory_review_20261126.json` (blob 21163fe7bfefc4da415318c44ee342fc5d2c3b6c)

## Coverage

Exactly **414** unique candidate IDs are assigned once: pages 1–16, the single unresolved page-20 width candidate (1853 mm), and page 21. Pages 17–19 are reused from existing Stepway technical/equipment reviews. Page 20 is **partially included**, not wholly included or excluded: only the 1853 mm candidate is retained for deferred reconciliation; the other 26 page-20 candidates are already covered by the completed crosswalk, existing observations, cargo reconciliation or explicit exclusions. The earlier 440-candidate “new scope” included all 27 page-20 candidates; DIM-004 keeps the 1853 mm mirror-state semantics open. The correct residual scope is therefore 414, not 413.

| Page | Candidates | Decision | Disposition |
|---:|---:|---|---|
| 1 | 1 | `descriptive_non_import` | Okładka — identyfikacja publikacji, bez obserwacji pojazdu. |
| 2 | 20 | `descriptive_non_import` | Narracja i wyróżniki marketingowe; wskazania ładowności/pojemności zestawiono z istniejącym pokryciem cargo. Ekrany i wyposażenie nie są przypisywane do konfiguracji na podstawie strony narracyjnej. |
| 3 | 10 | `explicit_non_import` | Menu/nawigacja publikacji — bez obserwacji pojazdu. |
| 4 | 30 | `descriptive_non_import` | Opis stylistyki i materiału Starkle®; nie zamieniać języka marketingowego w atrybut techniczny bez kontraktu semantycznego. |
| 5 | 18 | `descriptive_non_import` | Opis gamy napędów; dane techniczne należy rozpatrywać wyłącznie w tabeli strony 17 i istniejących raportach technicznych. |
| 6 | 21 | `descriptive_non_import` | Opis komfortu, ekranów i e-shiftera; przypisanie do wersji wymaga dokładnego źródła macierzowego/cennika. Zachować przypis o Eco-G 120 auto. |
| 7 | 10 | `descriptive_non_import` | Opis wnętrza, składania siedzeń i relingów; nie rozstrzyga samodzielnie zastosowania do konkretnej konfiguracji. |
| 8 | 18 | `descriptive_non_import` | Opis YouClip. Zachować rozdział: trzy punkty standardowe oraz dwa dodatkowe dostępne jako akcesoria; nie tworzyć wartości per konfiguracja. |
| 9 | 32 | `descriptive_non_import` | Opis trzech odrębnych systemów Media Control, Media Display i Media Nav Live. Nie scalać systemów; konflikt Media Nav Live między stronami 15 i 19 pozostaje nierozstrzygnięty. |
| 10 | 30 | `descriptive_non_import` | Opis systemów wspomagania; bez wnioskowania o dostępności w poszczególnych wersjach. |
| 11 | 9 | `explicit_non_import` | Interaktywne menu wyposażenia — nagłówki/nawigacja, bez obserwacji pojazdu. |
| 12 | 16 | mixed: 14 `requires_entity_mapping`, 2 `explicit_non_import` | Siedem nazw lakierów i przypisy pozostają do mapowania bez normalizacji ani wnioskowania o dopłatach. „Zdjęcia poglądowe” i „POBIERZ DACIA AR” są wyłączone jako elementy ilustracyjno-nawigacyjne. |
| 13 | 55 | `requires_existing_evidence_reconciliation` | Podsumowanie Essential; konflikt sformułowania „czarne modułowe relingi dachowe” z odrębnymi wierszami macierzy na stronie 18. Zachować konflikt, nie importować z tej strony. |
| 14 | 41 | `requires_existing_evidence_reconciliation` | Podsumowanie Expression — wtórne wobec macierzy stron 18–19; ponownie użyć istniejących analiz i nie dublować rozstrzygnięć. |
| 15 | 44 | `requires_existing_evidence_reconciliation` | Podsumowanie Extreme — wtórne wobec macierzy stron 18–19; zachować rozróżnienie wyposażenia standardowego i pakietów/opcji oraz konflikt Media Nav Live. |
| 16 | 42 | mixed: 40 `requires_entity_mapping`, 2 `explicit_non_import` | Opisy i parametry akcesoriów wymagają mapowania encji oraz osobnego dowodu kompatybilności/zastosowania; nie są wyposażeniem standardowym. „POBIERZ KATALOG AKCESORIÓW” jest wyłączone jako nawigacja. |
| 21 | 16 | `explicit_non_import` | Nota prawna, zastrzeżenia rynkowe i wydawnicze — nie są obserwacjami pojazdu. |

| 20 | 1 | `requires_existing_evidence_reconciliation` | Candidate 1853 mm remains open under page-20 crosswalk finding DIM-004: 1784 mm overall_width conflicts with a source describing 1853/2012 mm as folded/unfolded mirror width. Do not import until the visual label and mirror state are verified. |

## Required semantic safeguards

- Page 8: keep three standard YouClip mounts separate from two optional accessory mounts; no per-configuration numeric mapping.
- Page 9: Media Control, Media Display and Media Nav Live remain distinct; preserve the unresolved page-15/page-19 Media Nav Live conflict.
- Page 12: preserve the seven literal paint names and the metallic/non-metallic and Essential footnotes; do not infer normalized colour equivalence or surcharges. The illustrative-photo note and Dacia AR download prompt are explicit non-import navigation/illustration candidates.
- Page 13: preserve the roof-rail wording conflict with the detailed page-18 matrix; do not import the summary wording.
- Pages 14–15: reuse detailed page-18/19 evidence; do not infer missing matrix marks or collapse standard/package/option distinctions.
- Page 16: map accessory claims only to accessory entities and retain separate compatibility/applicability evidence; never map them as standard vehicle equipment. The accessory-catalogue download prompt is explicit non-import navigation.
- Page 20: only the 1853 mm candidate is retained as an explicit open reconciliation item; all other 26 page-20 candidates remain covered by the completed crosswalk, existing observations, cargo reconciliation or explicit exclusions.
- Pages 17–19: no duplicate work or imports in this residual report.

## Interpretation

Candidate-level review refinement: the page-12 illustrative-photo/Dacia AR prompts and page-16 accessory-catalogue prompt are explicitly classified as non-import navigation/illustration candidates rather than being swept into the page-level entity-mapping group. The JSON summary and per-page decision counts reflect these four exceptions.

This report provides a deterministic, candidate-ID-complete disposition layer by joining each exact ledger candidate to the existing generic review membership and applying the Stepway-specific page decisions from the source inventory and prior findings. “Closed non-import” means the candidate is intentionally retained as descriptive/legal/navigation evidence, not that every associated feature is absent from the vehicle. Deferred decisions remain deferred. No master data, import specification, package state or canonical counters are changed.

The JSON sidecar contains all 414 exact candidate IDs, original extracted text, source page/line anchors, generic group membership, and the Stepway-specific decision/rationale. Use it as the machine-readable audit record.

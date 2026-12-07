# Dacia Knowledge Base

# Roadmap

Ten dokument opisuje trwały kierunek rozwoju projektu. Bieżący i następny pakiet nie są tutaj duplikowane.

Aktualny stan operacyjny znajduje się w:

- `project/state.json` — kanoniczny stan maszynowy,
- `project/STATE_SUMMARY.md` — generowane podsumowanie dla człowieka.

Kontrola spójności:

```bash
python tools/dkb.py project-state --check
```

---

# Vision

Celem projektu jest stworzenie kompletnej, weryfikowalnej i maszynowo czytelnej bazy wiedzy dotyczącej samochodów marki Dacia.

Repozytorium ma umożliwiać:

- przechowywanie danych technicznych i handlowych,
- powiązanie każdej obserwacji ze źródłem i datą,
- automatyczną walidację jakości i spójności,
- deterministyczne raporty kompletności, porównania i eksporty,
- eksport danych do SQLite oraz innych formatów użytkowych,
- stopniowe rozszerzanie zakresu modeli bez osłabiania modelu danych.

---

# Strategic Direction

## 1. Source-backed data quality

- utrzymywać konserwatywną zasadę niewnioskowania brakujących wartości,
- zachowywać dokładną proweniencję i kontekst obserwacji,
- rozwijać dane wyłącznie na podstawie zweryfikowanych źródeł,
- rozstrzygać niejednoznaczności przez jawne decyzje architektoniczne.

## 2. Reporting and completeness

- rozwijać porównania konfiguracji, modeli i wersji,
- utrzymywać źródłową historię zmian cen i wyposażenia według `project/CHANGE_HISTORY_PLAN.md`,
- poprawiać użyteczność raportów bez zmiany semantyki danych,
- utrzymywać deterministyczne katalogi kodów, filtrów i kontekstów,
- publikować artefakty jakościowe możliwe do ponownego odtworzenia,
- budować deterministyczną, źródłowo udokumentowaną historię zmian cen katalogowych, wyposażenia, pakietów i ofert handlowych zgodnie z `project/PRICE_HISTORY_AND_CHANGELOG_PLAN.md`.

## 3. Import automation

- rozszerzać deklaratywne importy wartości,
- automatyzować ekstrakcję PDF dopiero po zachowaniu granic dowodowych,
- oddzielać ekstrakcję kandydatów od zatwierdzonego importu do master data,
- zapewniać pełną możliwość weryfikacji i wycofania każdej operacji.

## 4. Model and source expansion

Po zamknięciu bieżących luk i wyborze źródeł rozwijać kolejno:

- Duster,
- Jogger,
- Bigster,
- Spring,
- dalsze warianty Sandero i Sandero Stepway.

---

# Completed Foundations

- stabilna struktura repozytorium i praca przez Pull Requesty,
- zunifikowany interfejs `python tools/dkb.py`,
- walidacja struktury, referencji, statusów, reguł i UTF-8,
- atomowa budowa oraz pełna weryfikacja SQLite,
- źródłowy baseline Sandero i Sandero Stepway,
- model datowanych cen, wartości technicznych i dostępności wyposażenia,
- paliwowy kontekst obserwacji LPG i benzyny,
- deklaratywne importy wartości konfiguracji,
- pipeline kompletności, pokrycia źródeł, triage, dowodów i planowania luk,
- raporty porównawcze konfiguracji i katalog kodów pozycji,
- samodzielny interaktywny HTML porównań z filtrowaniem i proweniencją,
- deterministyczna shortlista konfiguracji z filtrami ceny, napędu, skrzyni, miejsc i wyposażenia,
- interaktywna przeglądarkowa shortlista konfiguracji z pełnym snapshotem i testami parytetu semantyki,
- transakcyjny pakiet porównań z shortlisty z grupowaniem według jednorodnych zakresów i manifestem SHA-256,
- trwały wybór konfiguracji w przeglądarce z deterministycznym eksportem JSON i TXT zgodnym z pakietem porównań,
- interaktywna shortlista v1.2 z grupowanym wyborem wyposażenia, trwałym panelem zaznaczeń i źródłowym wyliczaniem cen pakietów,
- zależny wybór modelu i wersji, pojedynczy filtr skrzyni oraz wielokrotny filtr napędów przygotowany dla `data-products-v1.1.0`,
- kanoniczny model nazwanych pakietów i opcji oraz ośmioarkuszowy filtrowalny skoroszyt porównań,
- deterministyczny XLSX z identycznymi bajtami na Linuxie oraz Windows,
- wersjonowane, deterministyczne archiwa produktów z manifestem, SHA-256 i ręczną publikacją GitHub Release,
- pierwsze publiczne wydanie `data-products-v1.0.0` z trzema pobranymi i ponownie zweryfikowanymi assetami,
- publiczne wydanie `data-products-v1.1.0` z poprawionym selektorem HTML, 67 konfiguracjami, 17 zakresami i trzema ponownie zweryfikowanymi assetami,
- poprawka `data-products-v1.1.1` usuwająca pętlę odświeżania DOM i opóźnienia przy wyborze wyposażenia, z ponowną weryfikacją publicznych assetów,
- interaktywna shortlista HTML v1.3 z dynamicznymi fasetami wyposażenia, porównaniem wielu konfiguracji oraz deterministycznymi miniaturami modeli działającymi całkowicie offline,
- poprawka `data-products-v1.1.2` upraszczająca wybór wyposażenia do jednego filtra oraz pokazująca status seryjny, pakiet lub opcję przy cenie dopasowanego wariantu,
- pakiet przeglądarki `v1.3.0` z pionowymi filtrami, pełnym porównaniem wyposażenia, trybem „Pokaż tylko różnice”, sylwetkami modeli i datowanym intake konfiguratorów producenta,
- publiczne wydanie `data-products-v1.3.0` z pełnym porównaniem wyposażenia, pionowymi filtrami, sylwetkami modeli i niezależnie zweryfikowanymi trzema assetami,
- pierwszy import oficjalnego konfiguratora na poziomie pięciu dokładnych konfiguracji Sandero Stepway Eco-G 120, z cenami, wyróżnikami wyposażenia i jawnym zakazem przenoszenia opcji między napędami,
- publiczne wydanie `data-products-v1.4.0` z konfiguratorowym importem Stepway, trzema niezależnie zweryfikowanymi assetami i dokładnym powiązaniem tagu z zielonym commitem,
- import oficjalnych stron Sandero na poziomie czterech dokładnych stanów Eco-G 120, z dwiema nowymi konfiguracjami automatycznymi, czterema cenami, 16 wyróżnikami seryjnymi i nowym zakresem porównawczym,
- publiczne wydanie `data-products-v1.5.0` z konfiguratorowym importem Sandero, trzema niezależnie zweryfikowanymi assetami i dokładnym powiązaniem tagu z zielonym commitem,
- pakiet interfejsu `v1.6.0` z oficjalnymi zdjęciami modeli i fallbackiem offline, kaflami w stylu konfiguratora, źródłowo kompletnymi fasetami wyposażenia oraz pełnym porównaniem danych technicznych i wyposażenia,
- publiczne wydanie `data-products-v1.6.0` z trzema niezależnie zweryfikowanymi assetami, dokładnym powiązaniem tagu z zielonym commitem i audytem opublikowanego HTML,
- poprawka `data-products-v1.6.1` naprawiająca widoczne wyszukiwanie wyposażenia, zachowanie zaznaczeń i kompatybilne fasety, z niezależną weryfikacją publicznych assetów oraz dokładnego HTML,
- publiczne wydanie `data-products-v1.7.0` z 72 konfiguracjami, 19 niezależnymi zakresami, 83-elementowym archiwum, dokładnym powiązaniem tagu z zielonym commitem oraz niezależnym audytem assetów, offline workspace i opublikowanego HTML,
- publiczne wydanie `data-products-v1.8.0` z 85-elementowym archiwum, przekrojową nawigacją pięciu rodzin modeli, 19 zachowanymi zakresami, dokładnym powiązaniem tagu z zielonym commitem oraz niezależnym audytem trzech assetów i offline workspace,
- publiczne wydanie `data-products-v1.8.1` z naprawionym filtrowaniem wyposażenia, kolejnością modeli według minimalnej ceny katalogowej, niezmienionym 85-elementowym archiwum i niezależnym audytem publicznych assetów, shortlisty oraz offline workspace,
- przekrojowy import dwóch myląco niepełnych cech wyposażenia z dziewięciu oficjalnych stron wersji: 31 obserwacji anteny typu „płetwa rekina”, sześć aktualizacji składanych lusterek Joggera Journey i jawny non-import Dustera,
- trzy dokładne konfiguracje Duster Eco-G 120 automatic z oficjalnych kart samochodów, trzema cenami katalogowymi, dwoma pozytywnymi stanami składanych lusterek, dziewięcioma wartościami silnikowymi i odrębnym zakresem porównawczym,
- dokładne wyposażenie trzech automatów Duster Eco-G 120 z 203 nowymi obserwacjami, czterema źródłowo wycenionymi pakietami i odrębnymi stanami pakietów wybranych w konkretnych egzemplarzach,
- automatyczne dane homologacyjne Duster Eco-G 120: 60 wartości skalarnych i 18 przedziałów mocy, momentu, osiągów, WLTP, mas oraz holowania, bez dziedziczenia niepotwierdzonego bagażnika,
- sześć katalogowych obserwacji bagażnika ISO 3832 dla Duster Eco-G 120 automatic: 439 dm3 bez koła zapasowego i 1373 dm3 maksymalnej pojemności dla Expression, Extreme i Journey, z zachowaniem benzynowego CO2 jako niewiadomego,
- pięć zarchiwizowanych oficjalnych broszur Bigster, Jogger, Sandero, Sandero Stepway i Duster z przypiętymi SHA-256, modelowymi relacjami źródłowymi oraz audytem luk zachowującym kontekst standardu pomiaru, siedzeń, biegu i wyposażenia bagażnika,
- publiczne wydanie `data-products-v1.2.0` z dynamicznymi fasetami wyposażenia, bezpośrednim porównaniem wielu konfiguracji, offline miniaturami modeli i trzema ponownie zweryfikowanymi assetami,
- zweryfikowane pobieranie i bezpieczne rozpakowanie jawnej wersji publicznego wydania do lokalnego workspace,
- deterministyczna lokalna strona startowa HTML łącząca produkty, zakresy porównań i proweniencję wydania,
- całkowicie offline'owa i tylko do odczytu ponowna weryfikacja assetów, rozpakowanych plików, indeksu i lokalnych odnośników workspace,
- jeden źródłowy przewodnik konsumencki obejmujący pobranie, nawigację, wybór, własne porównania, proweniencję i kontrolę integralności,
- wersjonowany workflow publikacji pakietów,
- kanoniczny `project/state.json`, automatyczna synchronizacja dokumentacji i polityka `ACTION_REQUIRED`.
- źródłowy katalog, wyposażenie, oferty handlowe i techniczne specyfikacje Bigster MY26 dla 14 konfiguracji.
- deterministyczna kolejka 52 małych paczek przeglądu dla 1 266 niejednoznacznych i nierozstrzygniętych kandydatów PDF, z zachowaniem źródła, strony, tekstu i dowodów oraz bez automatycznej promocji.
- autorski przegląd 23 niejednoznacznych fragmentów technicznej tabeli Bigstera ze strony 20, z 36 wybranymi sygnaturami, 143 rekordami dowodowymi, zachowanymi odroczeniami Hybrid-G 150 i jawnym zakazem podstawiania dowodów między atrybutami,
- autorski przegląd 16 niejednoznacznych fragmentów tabeli Joggera ze strony 19, z 3 wybranymi sygnaturami, 28 rekordami oraz zachowanymi konfliktami etykiet mas i Hybrid 155.
- autorski przegląd 5 niejednoznacznych fragmentów tabeli Sandero ze strony 17, z 8 wybranymi sygnaturami i 16 rekordami oraz zachowanymi granicami TCe/manual i masy pojazdu względem masy zespołu.
- autorski przegląd 4 niejednoznacznych fragmentów tabeli Sandero Stepway ze strony 17, z 5 wybranymi sygnaturami i 15 rekordami oraz jawnym odrzuceniem dowodów między etykietą układu kierowniczego i sąsiednimi wierszami mas.
- autorski przegląd pojedynczego niejednoznacznego wiersza układu kierowniczego Dustera ze strony 21, z 1 wybraną sygnaturą i 3 rekordami Hybrid 155 oraz jawnym odrzuceniem dowodów średnicy zawracania, hamulców, opon, masy i ładowności,
- autorski przegląd 26 niejednoznacznych kandydatów wyposażenia Dustera ze strony 23, z 6 pokrytymi i 20 częściowo pokrytymi decyzjami, 43 sygnaturami i 518 rekordami oraz zachowaniem symboli standardu, opcji, niedostępności i granic pakietów,
- autorski przegląd 11 niejednoznacznych kandydatów wyposażenia Dustera ze strony 22, z 3 pokrytymi i 8 częściowo pokrytymi decyzjami, 23 sygnaturami i 524 rekordami oraz zachowaniem granic wierszy ESC/HSA, pasów bezpieczeństwa, zestawu wskaźników i czujników parkowania,
- autorski przegląd 7 niejednoznacznych kandydatów wyposażenia Bigstera ze strony 22, z 3 pokrytymi i 4 częściowo pokrytymi decyzjami, wszystkimi 18 sygnaturami i 126 rekordami oraz zachowaniem granic klimatyzacji, konsol centralnych i pakietów zimowych,
- autorski przegląd 5 niejednoznacznych kandydatów wyposażenia Joggera ze strony 20, z 3 częściowo pokrytymi decyzjami, 1 kontekstem bez importu i 1 odroczonym konfliktem kamery, 8 sygnaturami i 154 rekordami oraz zachowaniem granic ESC/HSA i poduszek powietrznych,
- autorski przegląd pojedynczego kandydata panoramicznego dachu Bigstera ze strony 21, z 1 pokrytą decyzją, wszystkimi 3 sygnaturami i 14 rekordami oraz zachowaniem stanów niedostępny, opcjonalny i standardowy,
- autorski przegląd pojedynczego kandydata kamery cofania Sandero ze strony 18, z 1 odroczonym konfliktem stanu Expression między broszurą i cennikiem a późniejszą stroną oficjalną, obiema sygnaturami i 4 rekordami oraz zachowaniem odrębnego stanu Journey,
- autorski przegląd pojedynczego wspólnego wiersza regulatora i ogranicznika prędkości Sandero ze strony 19, z 1 pokrytą decyzją, obiema standardowymi sygnaturami i 4 rekordami oraz zachowaniem dwóch odrębnych atrybutów i trzech seryjnych stanów wersji,
- autorski przegląd pojedynczego kandydata relingów dachowych Sandero Stepway ze strony 18, z 1 pokrytą decyzją, 1 wybraną sygnaturą i rekordem zwykłych relingów oraz 1 zachowaną i jawnie odrzuconą sygnaturą relingów modułowych z 2 rekordami sąsiedniego wiersza,
- autorski przegląd pierwszych 40 nierozstrzygniętych kandydatów tabel technicznych Bigstera ze strony 20, z 16 błędami niedopasowania sygnatury, 24 fragmentami kontekstowymi, 18 wizualnymi grupami wierszy, zerem przypiętych dowodów oraz odwołaniem do wcześniejszej decyzji dotyczącej tylnych hamulców,
- autorski przegląd pozostałych 29 nierozstrzygniętych kandydatów tabel technicznych Bigstera ze strony 20, z 8 błędami niedopasowania sygnatury, 21 fragmentami, etykietami, przypisami i notami kontekstowymi, 16 wizualnymi obszarami, zerem przypiętych dowodów oraz literalnym zachowaniem sekwencji `1960**` i `2002 / 1981`,

## Completeness-first package ordering

Pakiet Spring z 1 sierpnia 2026 r. świadomie wyprzedził planowany import lakierów Bigstera: trzy istniejące konfiguracje Springa nie miały wartości technicznych, a oficjalna broszura pozwalała bezpiecznie uzupełnić 54 wartości, trzy zakresy i trzy konteksty bagażnika. Kolejność dalszych pakietów ma być ponownie wyznaczana z aktualnej analizy wpływu na pola „brak danych”, a nie z historycznego `next_package`.

## Verified tooling baseline

<!-- dkb:documentation-baseline:roadmap:start -->
- 2056 testów automatycznych,
- deterministyczna komenda `documentation-baseline` z kontrolą bieżących podsumowań,
<!-- dkb:documentation-baseline:roadmap:end -->

- 51 deklarowanych relacji między tabelami,
- kompatybilność kompilacji i testów w Pythonie 3.10 i 3.13,
- pełna walidacja danych, SQLite i artefaktów w Pythonie 3.13,
- kontrole stanu projektu i autonomii na Linuxie oraz Windows.

---

# Backlog

## Reporting

- wybór najwyżej wartościowego kolejnego pakietu raportowego,
- porównania modeli i wersji wykraczające poza bieżące konfiguracje,
- dalsze stabilne formaty raportów dla użytkowników zewnętrznych.

## Data

- Spring: utrzymywać bezpośrednią macierz 42 atrybutów wyposażenia oddzielnie od pakietów Techno/Power/City, przewodu typu 2, kolorów i danych technicznych; kolejne rekordy dodawać wyłącznie w granicach jawnego źródła.
- dalsze pakiety, opcje i reguły zgodności po uzyskaniu jednoznacznych źródeł handlowych,
- dalsze techniczne wartości konfiguracji,
- dalsze wyposażenie wersji i konfiguracji,
- rozszerzanie pokrycia źródłami.


## Canonical parameter names and cross-model normalization — deferred until after v1.21.0

- [ ] **Jogger completeness review:** investigate the many product-interface values shown as "brak wpisu w bazie" and determine, for each affected parameter/configuration, whether the source data is genuinely absent, not yet imported, stored under another attribute, or hidden by a naming/mapping mismatch. Do not fill gaps by inference.
- [ ] **Canonical attribute identity:** define and use one stable canonical identifier for each semantically identical parameter across all model families, independent of the displayed Polish or English label.
- [ ] **Multilingual labels and aliases:** maintain Polish and English display labels, plus verified historical/source synonyms, as aliases of the canonical attribute instead of creating separate attributes solely because wording or language differs.
- [ ] **Duplicate detection and consolidation:** identify parameters duplicated under similar names and consolidate only when their meaning, unit, measurement basis, scope and applicability are demonstrably equivalent. Preserve distinct attributes where those semantics differ.
- [ ] **Evidence-backed mapping:** document every alias-to-canonical mapping with its rationale and source/context; ambiguous cases must remain explicitly unresolved rather than being merged speculatively.
- [ ] **Cross-model audit:** audit Jogger first, then compare the affected attribute vocabulary and mappings across all supported models so that the same concept is represented consistently without losing model-specific distinctions.
- [ ] **Data and interface migration:** update canonical metadata, source mappings, reports, filters, comparisons and exports consistently; preserve existing observations and provenance, and ensure legacy labels remain understandable where needed.
- [ ] **Quality safeguards:** add automated checks for duplicate canonical identities, unmapped aliases, conflicting labels/units, accidental semantic merges, and misleading "brak wpisu w bazie" states; add regression tests for completeness and cross-model consistency.

**Release boundary:** this is a data-model and product-quality workstream for a version after data-products-v1.21.0. Do not modify the existing v1.21.0 candidate, its data snapshot, or its release assets. Begin only after the v1.21.0 release decision, with a reviewed mapping proposal and source-backed migration plan.

## Data-product interface — deferred until after v1.21.0

- [ ] **Fuel-first engine selection:** in the interactive data-product shortlist/configurator, place the fuel selector before the engine selector.
- [ ] The selected fuel must dynamically restrict the engine selector to engines compatible with that fuel, using the repository's canonical configuration/compatibility data rather than a duplicated hard-coded mapping.
- [ ] When the user changes fuel, immediately refresh the available engine choices. If the currently selected engine is no longer compatible, clear it (or select a valid default only when that default is unambiguous and deterministic); never retain an invalid fuel/engine combination.
- [ ] Keep the behavior consistent for initial page load, changing model/version, clearing filters, and restoring saved selections.
- [ ] Add automated tests for fuel-to-engine compatibility, option filtering, invalid-selection reset, and regression cases across the supported fuel types.
- [ ] Verify keyboard/accessibility behavior and that shortlist results, comparison selection, and exported selections respect the active fuel/engine constraints.

**Release boundary:** this is a deferred enhancement for the next data-product version after data-products-v1.21.0. Do not modify or rebuild the already generated v1.21.0 candidate for this item. Implement only after the v1.21.0 release decision is complete, as a separate scoped change with tests and a newly generated candidate.

## Data-product model visuals — deferred until after v1.21.0

- [ ] **Striker model thumbnail:** add a thumbnail for Dacia Striker analogous in purpose, presentation, sizing and visual treatment to the thumbnails used for the other model families in the product interface.
- [ ] Use an appropriately licensed/officially sourced image or the project's established model-visual asset convention; retain a deterministic local fallback so the model remains identifiable in offline workspaces.
- [ ] Ensure the thumbnail is connected to the Striker model entry (not merely displayed as a generic placeholder), and verify its appearance in the shortlist, navigation and offline package.
- [ ] Add or update automated checks for asset presence, deterministic packaging and local/offline references.

**Release boundary:** this is deferred to the next data-product version after data-products-v1.21.0. Do not modify or rebuild the existing v1.21.0 candidate for this item. Implement it after the v1.21.0 release decision as a separate scoped change.

## Import

- automatyczny potok ekstrakcji PDF,
- ekstrakcja tabel i specyfikacji,
- kontrola pochodzenia kandydatów,
- bezpieczne generowanie deklaratywnych specyfikacji importu.

## Tooling

- dalsza redukcja ręcznego powielania stanu,
- automatyczne kontrole zgodności dokumentów kontraktowych,
- czytelniejsze raportowanie przyczyn `ACTION_REQUIRED`,
- okresowe przeglądy utrzymywalności workflow,
- automatyczne wykrywanie bezpośrednich i przechodnich zależności raportów oraz fail-closed preflight publikacyjny.

---

# Current Work

Nazwy, cele i statusy bieżącego oraz następnego pakietu są generowane wyłącznie z `project/state.json` do `project/STATE_SUMMARY.md`.

Nie należy dodawać do tego dokumentu ręcznych sekcji `Current Sprint` ani `Next Sprint`.

---

# Historical Record

Szczegółowe dawne sekcje sprintów pozostają dostępne w historii Git oraz w `project/reviews/`.

Granica migracji została opisana w:

- `project/history/legacy-narrative-migration-2026-07-17.md`.
## Portfolio model-family release integration

The verified family-summary JSON, Markdown and HTML are integrated into new deterministic release archives. The next package prepares immutable Data Products v1.12.0 assets.

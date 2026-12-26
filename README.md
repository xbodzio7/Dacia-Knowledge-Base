# Dacia Knowledge Base (DKB)

**Kompendium kupującego:** otwarta baza danych i narzędzia do porównywania modeli i konfiguracji Dacii. Dane o wyposażeniu, parametrach technicznych i cenach katalogowych pochodzą ze wskazanych, datowanych źródeł.

> **Aktualność:** wydanie **v1.21.0** (7 grudnia 2026 r.) zawiera dane ze stanu na **2 listopada 2026 r.** To nie są dzisiejsze ceny ani oferta dealera. Przed zakupem sprawdź aktualny cennik.

## Co możesz zrobić

- Filtrować i porównywać konfiguracje: model, napęd, skrzynia, cena, wyposażenie.
- Pobrać pakiet offline ze stroną HTML i skoroszytem XLSX (105 konfiguracji, 27 zakresów porównań).
- Sprawdzić pochodzenie danych w plikach CSV.

## Szybki start

**Bez instalowania Pythona:** pobierz archiwum ZIP z [wydania v1.21.0](https://github.com/xbodzio7/Dacia-Knowledge-Base/releases/tag/data-products-v1.21.0) (ok. 97 MB), rozpakuj i otwórz `shortlist/configuration-shortlist.html`.

**Z weryfikacją integralności** (z katalogu repozytorium, zalecany Python 3.14):

```bash
python tools/dkb.py data-product-release-download --version 1.21.0 --output-directory ../dkb-data-products-v1.21.0
```

**Z bieżących danych w repozytorium:**

```bash
python tools/dkb.py configuration-shortlist --model sandero_iii --html shortlist.html
```

Kody modeli są w `data/master/models.csv`, a lista komend: `python tools/dkb.py --help`.

Strona `docs/index.html` jest przygotowana; publikacja na GitHub Pages nastąpi po zakończeniu audytu danych.

## Zasady danych

- Źródłem prawdy są pliki CSV w `data/master/`.
- Brak informacji nie oznacza, że wyposażenie jest niedostępne.
- Brakujących wartości projekt nie zgaduje.
- Ceny to datowane ceny katalogowe.

## Dokumentacja

- [Przewodnik użytkownika pakietu danych](project/guides/data-product-consumer-guide.md)
- [Opis narzędzi](project/guides/cli-reference.md)
- [Wersje Pythona](project/guides/python-runtime-support.md)
- [Start dla współtwórców i sesji AI](project/START_HERE.md)
- [Stan projektu](project/state.json)
- [Kryteria ukończenia i wydań](project/PRODUCT_COMPLETION_STANDARD.md)
- [Historia zmian](CHANGELOG.md)

## Licencja

Licencja MIT obejmuje wyłącznie autorski kod i dokumentację. Nie obejmuje znaków towarowych, zdjęć, broszur, cenników ani innych materiałów Dacii/Renault. Szczegóły: [prawa do materiałów źródłowych](project/SOURCE_MATERIAL_RIGHTS.md).

## Stan repozytorium

<!-- dkb:documentation-baseline:readme:start -->
Zweryfikowany model obejmuje 2217 testów, 49 pliki CSV, 24918 rekordów
danych, 51 relacje między tabelami, 9318 wartości konfiguracji, 278 skalarnych specyfikacji importu, 490 zakresów konfiguracji i 28
specyfikacji zakresów oraz 11387 rekordów dostępności wyposażenia.
Katalog zawiera 422 kanonicznych atrybutów i 30 kategorii atrybutów. Baza
SQLite obejmuje 49 tabele i 24918 rekordów, pozostaje zgodna z CSV, a wszystkie
źródłowe pliki CSV są zapisane jako UTF-8.
<!-- dkb:documentation-baseline:readme:end -->

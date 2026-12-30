#!/usr/bin/env python3
"""Build docs/index.html, the buyer page for the current offer, from data/master.

Usage: python tools/offer_page.py
"""

from __future__ import annotations

import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODELS = {"sandero_iii": "Sandero", "sandero_stepway_iii": "Sandero Stepway",
          "duster_iii": "Duster", "jogger": "Jogger", "bigster": "Bigster",
          "spring": "Spring", "striker": "Striker"}
# key: (attributes in order of preference, unit)
FIELDS = {
    "power": (("hybrid_system_power_total", "engine_power", "electric_motor_power"), "kW"),
    "consumption": (("fuel_consumption_combined",), "l/100 km"),
    "energy": (("electric_energy_consumption",), "kWh/100 km"),
    "length": (("overall_length",), "mm"),
    "mass": (("minimum_kerb_weight", "minimum_mass_running_order_without_options",
              "kerb_weight"), "kg"),
    "trailer": (("braked_trailer_weight",), "kg"),
    "seats": (("number_of_seats",), ""),
}
FUELS = {"": "", "petrol": "benzyna", "lpg": "LPG"}


def rows(path: str) -> list[dict[str, str]]:
    with (ROOT / path).open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


_DRIVE_PREFIXES_PL = (
    ("mild hybrid-G", "miękka hybryda-G"),
    ("mild hybrid", "miękka hybryda"),
    ("hybrid-G", "hybryda-G"),
    ("hybrid", "pełna hybryda"),
    ("tribrid", "hybryda trójtrybowa"),
    ("electric", "napęd elektryczny"),
)


def drive_label_pl(label: str) -> str:
    """Translate the generic powertrain family while preserving its designation."""
    raw = str(label).strip()
    folded = raw.casefold()
    for prefix, translated in _DRIVE_PREFIXES_PL:
        if folded.startswith(prefix.casefold()):
            return translated + raw[len(prefix):]
    return raw


def fuel_of(label: str) -> str:
    if label.startswith("electric"):
        return "prąd"
    if "Eco-G" in label or "-G " in label or label.startswith("tribrid"):
        return "benzyna + LPG"
    if label.startswith("hybrid 155"):
        return "hybryda"
    return "benzyna"


def numbers_in(text: str, unit: str) -> list[float]:
    """Figures in a display text, ignoring units and the KM conversion."""
    for noise in (unit, "(VDA)"):
        if noise:
            text = text.replace(noise, " ")
    return [float(v.replace(",", ".")) for v in re.findall(r"\d+(?:,\d+)?", text)]


def number(text: str) -> str:
    return text.replace(".", ",")


def commercial() -> tuple[dict, dict, dict]:
    """Return equipment status, priced options/packages and paints per configuration."""
    status: dict[str, dict[str, tuple[str, str]]] = {}
    for row in sorted(rows("data/master/configuration_attribute_availability.csv"),
                      key=lambda r: r["observation_date"]):
        status.setdefault(row["configuration_code"], {})[row["attribute_code"]] = (
            row["availability_status"], row["observation_date"])
    items = {r["code"]: r for r in rows("data/master/commercial_items.csv")}
    content: dict[str, set[str]] = {}
    for row in rows("data/master/commercial_item_attributes.csv"):
        content.setdefault(row["commercial_item_code"], set()).add(row["attribute_code"])
    history: dict[tuple[str, str], list[dict[str, str]]] = {}
    for row in rows("data/master/commercial_item_configurations.csv"):
        key = (row["configuration_code"], row["commercial_item_code"])
        history.setdefault(key, []).append(row)
    options: dict[str, list] = {}
    paints: dict[str, list] = {}
    for (config, code), found in sorted(history.items()):
        found.sort(key=lambda r: r["price_date"])
        if found[-1]["availability_status"] not in ("optional", "standard"):
            continue
        priced = [r for r in found if r["amount"]
                  and r["availability_status"] in ("optional", "standard")]
        entry = {"name": items[code]["name"],
                 "price": int(float(priced[-1]["amount"])) if priced else None,
                 "date": priced[-1]["price_date"] if priced else found[-1]["price_date"],
                 "attrs": sorted(content.get(code, ()))}
        if any(word in code for word in ("colour", "paint", "two_tone")):
            paints.setdefault(config, []).append(entry)
        elif found[-1]["availability_status"] == "optional":
            options.setdefault(config, []).append(entry)
    return status, options, paints


def cargo() -> dict[tuple[str, str], tuple[str, list[float]]]:
    """Boot volume by seat position, with the measuring norm spelled out.

    Returns (configuration, "boot" | "boot_folded") -> (text, figures for filtering).
    VDA and plain litres are never mixed; filtering uses VDA where it exists.
    """
    context = {r["configuration_attribute_value_code"]: r
               for r in rows("data/master/configuration_cargo_volume_contexts.csv")}
    third = {"upright": "3. rząd rozłożony", "folded": "3. rząd złożony",
             "removed": "3. rząd wymontowany", "": ""}
    norms = {"vda_iso_3832": "l VDA", "ordinary_litre": "l (inna miara)", "": "l"}
    found: dict[tuple, list[tuple[str, float]]] = {}
    for row in rows("data/master/configuration_attribute_values.csv"):
        attribute = row["attribute_code"]
        if attribute not in ("boot_capacity", "cargo_volume_vda",
                             "maximum_cargo_volume_rear_seats_folded"):
            continue
        meta = context.get(row["code"])
        if meta and meta["compartment_code"] == "underfloor_compartment":
            continue
        folded = attribute.startswith("maximum_") or bool(
            meta and meta["second_row_state_code"] == "folded")
        basis = meta["measurement_basis_code"] if meta else (
            "vda_iso_3832" if attribute == "cargo_volume_vda" else "")
        key = (row["configuration_code"], "boot_folded" if folded else "boot",
               meta["third_row_state_code"] if meta else "", basis,
               "z kołem zapasowym" if meta and meta["spare_wheel_state_code"] == "present"
               else "z zestawem naprawczym"
               if meta and meta["tyre_repair_kit_state_code"] == "present" else "")
        found.setdefault(key, []).append((row["observation_date"], float(row["value"])))

    slots: dict[tuple[str, str], list] = {}
    for (config, name, row3, basis, wheel), values in sorted(found.items()):
        latest = max(date for date, _ in values)
        figures = sorted({v for date, v in values if date == latest})
        slots.setdefault((config, name), []).append((row3, basis, wheel, latest, figures))
    result = {}
    for slot, entries in slots.items():
        # Values without a stated context only fill gaps.
        if any(e[1] for e in entries):
            entries = [e for e in entries if e[1]]
        # Spare-wheel labels explain an unlabelled figure only when they cover it;
        # otherwise the newer of the two wins.
        for row3, basis, wheel, date, figures in list(entries):
            if wheel:
                continue
            labelled = [e for e in entries if e[:2] == (row3, basis) and e[2]]
            if not labelled:
                continue
            covered = set(figures) <= {v for e in labelled for v in e[4]}
            if covered or date <= max(e[3] for e in labelled):
                entries = [e for e in entries if e != (row3, basis, wheel, date, figures)]
            else:
                entries = [e for e in entries if e not in labelled]
        lines, numbers = [], {}
        for row3, basis, wheel, _, figures in sorted(
                entries, key=lambda e: (e[0], e[1] != "vda_iso_3832", e[2])):
            text = "–".join(f"{v:g}".replace(".", ",") for v in (
                figures if len(figures) == 1 else (figures[0], figures[-1])))
            prefix = f"{third[row3]}: " if row3 else ""
            suffix = f" {wheel}" if wheel else ""
            lines.append(f"{prefix}{text} {norms[basis]}{suffix}")
            numbers.setdefault(basis, []).extend(figures)
        best = numbers.get("vda_iso_3832") or next(iter(numbers.values()))
        result[slot] = ("; ".join(lines), best)
    return result


def main() -> None:
    excluded = {r["configuration_code"]
                for r in rows("data/reporting/current_offer_exclusions.csv")}
    unpublished = {(r["configuration_code"], r["key"])
                   for r in rows("data/reporting/key_data_not_published.csv")}
    versions = {r["code"]: r for r in rows("data/master/versions.csv")}
    prices: dict[str, dict[str, str]] = {}
    for row in rows("data/master/configuration_prices.csv"):
        old = prices.get(row["configuration_code"])
        if old is None or row["price_date"] > old["price_date"]:
            prices[row["configuration_code"]] = row

    observed: dict[tuple[str, str], list[tuple[str, str, str]]] = {}
    for row in rows("data/master/configuration_attribute_values.csv"):
        key = (row["configuration_code"], row["attribute_code"])
        observed.setdefault(key, []).append(
            (row["observation_date"], row["fuel_type_code"], number(row["value"])))
    for row in rows("data/master/configuration_attribute_value_ranges.csv"):
        key = (row["configuration_code"], row["attribute_code"])
        text = f'{number(row["minimum_value"])}–{number(row["maximum_value"])}'
        observed.setdefault(key, []).append(
            (row["observation_date"], row["fuel_type_code"], text))

    def describe(code: str, name: str) -> str | None:
        attributes, unit = FIELDS[name]
        for attribute in attributes:
            found = observed.get((code, attribute))
            if not found:
                continue
            newest = {fuel: max(d for d, f, _ in found if f == fuel)
                      for _, fuel, _ in found}
            # An unqualified figure and fuel-specific ones describe the same slot:
            # keep whichever is newer.
            if "" in newest and len(newest) > 1:
                specific = max(d for f, d in newest.items() if f)
                for fuel in list(newest):
                    if (fuel == "") == (specific >= newest.get("", "")):
                        del newest[fuel]
            texts = {}
            for fuel, latest in sorted(newest.items(), reverse=True):
                values = sorted({v for d, f, v in found if f == fuel and d == latest})
                suffix = f" {unit}" if unit else ""
                texts[fuel] = " lub ".join(values) + suffix
            if len(set(texts.values())) == 1:
                return next(iter(texts.values()))
            parts = [f"{FUELS.get(f, f)}: {t}" for f, t in texts.items()]
            return ", ".join(parts)
        return None

    status, options, paints = commercial()
    volumes = cargo()
    cars = []
    for config in rows("data/master/configurations.csv"):
        code = config["code"]
        if config["status"] != "active" or code in excluded:
            continue
        version = versions[config["version_code"]]
        price = prices[code]
        car = {"model": MODELS[version["model_code"]], "version": version["name"],
               "fuel": fuel_of(config["powertrain_label"]),
               "drive": drive_label_pl(config["powertrain_label"]),
               "gearbox": "manualna" if config["transmission_type"] == "manual"
               else "automatyczna",
               "price": int(float(price["amount"])), "date": price["price_date"],
               "n": {}}
        for name, (_, unit) in FIELDS.items():
            car[name] = describe(code, name)
            if car[name]:
                car["n"][name] = numbers_in(car[name], unit)
            if car[name] is None and (code, "braked_trailer" if name == "trailer"
                                      else name) in unpublished:
                car[name] = "producent nie podaje"
        for name in ("boot", "boot_folded"):
            car[name] = None
            if (code, name) in volumes:
                car[name], car["n"][name] = volumes[code, name]
        car["id"] = code
        car["eq"] = {a: {"standard": "s", "optional": "o", "package": "o",
                         "not_available": "n"}.get(v, "?")
                     for a, (v, _) in status.get(code, {}).items()}
        car["items"] = options.get(code, [])
        # Named colours without a price are covered by the priced paint entries.
        own = paints.get(code, [])
        car["paints"] = [p for p in own if p["price"] is not None] or own
        cars.append(car)
    cars.sort(key=lambda c: (c["price"], c["model"], c["version"], c["drive"]))

    # Show date coverage for data actually used by this page. These are source
    # observation dates, not a claim that the manufacturer's offer is current.
    included = {car["id"] for car in cars}

    def date_span(values: list[str]) -> str:
        valid = sorted({value for value in values if re.fullmatch(r"\d{4}-\d{2}-\d{2}", value)})
        return f"{valid[0]}–{valid[-1]}" if valid else "brak dat w danych"

    price_dates = [car["date"] for car in cars]
    option_dates = [item["date"] for car in cars for item in car["items"]]
    paint_dates = [item["date"] for car in cars for item in car["paints"]]
    equipment_dates = [date for code, attrs in status.items() if code in included
                       for _, date in attrs.values()]
    technical_dates = [date for (code, _), entries in observed.items() if code in included
                       for date, _, _ in entries]
    freshness = (
        '<p class="freshness"><strong>Zakres dat źródeł:</strong> '
        f'ceny bazowe: {date_span(price_dates)}; '
        f'opcje i pakiety: {date_span(option_dates)}; '
        f'kolory: {date_span(paint_dates)}; '
        f'dane techniczne: {date_span(technical_dates)}; '
        f'statusy wyposażenia: {date_span(equipment_dates)}.</p>'
        '<p class="freshness-note">Daty oznaczają daty zapisanych obserwacji źródłowych, '
        'a nie potwierdzenie bieżącej oferty producenta. Poszczególne rodzaje danych '
        'mogą pochodzić z różnych dokumentów i okresów.</p>'
        '<p class="freshness-note"><strong>Jak czytać luki:</strong> „brak danych” '
        'oznacza brak potwierdzonej wartości lub statusu — nie oznacza zera ani braku '
        'wyposażenia. „Producent nie podaje” oznacza, że producent nie publikuje '
        'danej wartości. Nieustalony status wyposażenia pozostaje jawnie oznaczony '
        'jako „brak danych”.</p>'
    )

    data = json.dumps(cars, ensure_ascii=False).replace("<", "\\u003c")
    template = (ROOT / "tools/offer_page_template.html").read_text(encoding="utf-8")
    target = ROOT / "docs/index.html"
    target.parent.mkdir(exist_ok=True)
    target.write_text(template.replace("__DATA__", data).replace(
        "__FRESHNESS__", freshness).replace(
        "__EQUIPMENT__", (ROOT / "tools/offer_page_equipment_pl.json").read_text(
            encoding="utf-8").replace("<", "\\u003c")), encoding="utf-8",
                      newline="\n")
    print(f"{target.relative_to(ROOT)}: {len(cars)} configurations")


if __name__ == "__main__":
    main()

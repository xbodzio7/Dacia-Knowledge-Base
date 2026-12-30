(function (root, factory) {
  "use strict";
  const pricing = root.DkbConfigurationPricingV12
    || (typeof require !== "undefined" ? require("./configuration_shortlist_v12_pricing.js") : null);
  const api = factory(pricing);
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  root.DkbConfigurationSelection = api;
})(typeof globalThis !== "undefined" ? globalThis : this, function (pricing) {
  "use strict";

  const COMMERCIAL_SELECTION_STORAGE_KEY = "dkb-commercial-selections-v1";

  const CATEGORY_LABELS = Object.freeze({
    ADAS: "Systemy wspomagania kierowcy", Acoustics: "Akustyka",
    Brakes: "Hamulce", Capacities: "Pojemności",
    Consumption: "Zużycie paliwa i energii", Dimensions: "Wymiary",
    Doors: "Drzwi i dostęp", Drivetrain: "Układ napędowy",
    "Driving Systems": "Prowadzenie i parkowanie", Efficiency: "Efektywność",
    "Electric System": "Instalacja elektryczna", Emissions: "Emisje",
    Engine: "Silnik", Exterior: "Nadwozie i wygląd zewnętrzny",
    HVAC: "Ogrzewanie, wentylacja i klimatyzacja", "Hybrid System": "Układ hybrydowy",
    Infotainment: "Multimedia", Lighting: "Widoczność i oświetlenie",
    Mirrors: "Lusterka", Performance: "Osiągi", Powertrain: "Zespół napędowy",
    Safety: "Bezpieczeństwo", Seats: "Fotele i kanapa", Steering: "Układ kierowniczy",
    Suspension: "Zawieszenie", Towing: "Holowanie", Transmission: "Skrzynia biegów",
    Weights: "Masy", Wheels: "Koła i opony", Windows: "Szyby",
    Comfort: "Komfort i wnętrze", Parking: "Parkowanie", Pozostałe: "Pozostałe"
  });

  function categoryLabel(category) {
    const artworkApi = typeof globalThis !== "undefined" ? globalThis.DkbConfigurationShortlistV12 : null;
    if (artworkApi && typeof artworkApi.categoryLabel === "function") return artworkApi.categoryLabel(category);
    return CATEGORY_LABELS[category] || String(category || "Pozostałe");
  }

  function catalogOrder(catalog) {
    return new Map(catalog.configurations.map((item, index) => [item.configuration_code, index]));
  }

  function configurationMap(catalog) {
    return new Map(catalog.configurations.map((item) => [item.configuration_code, item]));
  }

  function normalizeSelection(catalog, codes) {
    const order = catalogOrder(catalog);
    const values = codes == null ? [] : Array.from(codes);
    return [...new Set(values.map(String).map((code) => code.trim()).filter((code) => order.has(code)))]
      .sort((left, right) => order.get(left) - order.get(right));
  }

  function unionSelection(catalog, selectedCodes, addedCodes) {
    return normalizeSelection(catalog, [...(selectedCodes || []), ...(addedCodes || [])]);
  }

  function removeSelection(catalog, selectedCodes, removedCode) {
    return normalizeSelection(catalog, Array.from(selectedCodes || []).filter((code) => code !== removedCode));
  }

  function selectedConfigurations(catalog, selectedCodes) {
    const byCode = configurationMap(catalog);
    return normalizeSelection(catalog, selectedCodes).map((code) => byCode.get(code));
  }

  function commercialSelectionInput(commercialSelections, configurationCode) {
    if (!commercialSelections) return [];
    const value = commercialSelections instanceof Map
      ? commercialSelections.get(configurationCode)
      : commercialSelections[configurationCode];
    if (value == null) return [];
    return typeof value === "string" ? [value] : Array.from(value);
  }

  function commercialSelectionCodes(configuration, selectedCodes) {
    if (!pricing || typeof pricing.commercialChoiceItems !== "function") return [];
    const selected = new Set((selectedCodes || []).map(String));
    return pricing.commercialChoiceItems(configuration)
      .map((item) => item.code)
      .filter((code) => selected.has(code));
  }

  function normalizeCommercialSelectionState(catalog, candidate) {
    const result = {};
    for (const configuration of catalog.configurations || []) {
      const code = configuration.configuration_code;
      const normalized = commercialSelectionCodes(
        configuration,
        commercialSelectionInput(candidate, code)
      );
      if (normalized.length) result[code] = normalized;
    }
    return result;
  }

  function commercialSelectionStateMap(catalog, candidate) {
    return new Map(
      Object.entries(normalizeCommercialSelectionState(catalog, candidate))
        .map(([code, values]) => [code, new Set(values)])
    );
  }

  function commercialSelectionSnapshot(catalog, commercialSelections, selectedCodes) {
    const normalized = normalizeCommercialSelectionState(catalog, commercialSelections);
    const wanted = new Set(normalizeSelection(catalog, selectedCodes));
    return Object.fromEntries(
      Object.entries(normalized).filter(([code]) => wanted.has(code))
    );
  }

  function readCommercialSelectionStorage(catalog, storage) {
    if (!storage || typeof storage.getItem !== "function") return {};
    try {
      const parsed = JSON.parse(storage.getItem(COMMERCIAL_SELECTION_STORAGE_KEY) || "{}");
      if (!parsed || typeof parsed !== "object" || Array.isArray(parsed)) return {};
      return normalizeCommercialSelectionState(catalog, parsed);
    } catch (_error) {
      return {};
    }
  }

  function writeCommercialSelectionStorage(catalog, commercialSelections, storage) {
    if (!storage || typeof storage.setItem !== "function") return {};
    const normalized = normalizeCommercialSelectionState(catalog, commercialSelections);
    try {
      if (Object.keys(normalized).length) {
        storage.setItem(COMMERCIAL_SELECTION_STORAGE_KEY, JSON.stringify(normalized));
      } else if (typeof storage.removeItem === "function") {
        storage.removeItem(COMMERCIAL_SELECTION_STORAGE_KEY);
      }
    } catch (_error) {
      // The report remains usable when browser storage is unavailable.
    }
    return normalized;
  }

  function commercialSelectionExport(configuration, selectedCodes) {
    if (!pricing
      || typeof pricing.commercialChoiceItems !== "function"
      || typeof pricing.buildCommercialSelectionPreview !== "function") return null;
    const codes = commercialSelectionCodes(configuration, selectedCodes);
    if (!codes.length) return null;
    const choices = new Map(
      pricing.commercialChoiceItems(configuration).map((item) => [item.code, item])
    );
    const items = codes.map((code) => choices.get(code)).filter(Boolean).map((component) => ({
      code: component.code,
      name: component.name,
      kind: component.kind,
      amount: component.amount,
      currency_code: component.currency_code,
      price_date: component.price_date,
      source_code: component.source_code,
      equipment_codes: component.equipment_codes || [],
      selected_state_observed: Boolean(component.selected_state_observed),
      selected_state_observation_date: component.selected_state_observation_date || "",
      selected_state_source_code: component.selected_state_source_code || "",
      review_state: component.review_state || "",
      review_reason_code: component.review_reason_code || "",
      reviewed_on: component.reviewed_on || "",
      candidate_amount_pln: component.candidate_amount_pln,
      candidate_source_code: component.candidate_source_code || ""
    }));
    const preview = pricing.buildCommercialSelectionPreview(configuration, codes);
    return {
      selected_item_codes: codes,
      items,
      price_preview: {
        base_amount: preview.base_amount,
        known_surcharge: preview.known_surcharge,
        total_amount: preview.total_amount,
        total_is_complete: preview.total_is_complete,
        unknown_item_codes: preview.unknown_items.map((item) => item.code),
        multi_choice_compatibility_unverified: Boolean(preview.multi_choice_compatibility_unverified),
        compatibility_inference_performed: false
      }
    };
  }

  function exportResult(configuration, selectedCommercialCodes) {
    const result = {
      configuration_code: configuration.configuration_code,
      model_code: configuration.model_code,
      model_name: configuration.model_name,
      version_code: configuration.version_code,
      version_name: configuration.version_name,
      powertrain_label: configuration.powertrain_label,
      transmission_type: configuration.transmission_type,
      catalog_price: configuration.catalog_price,
      number_of_seats: configuration.number_of_seats,
      cargo_volumes: configuration.cargo_volumes || []
    };
    const commercialSelection = commercialSelectionExport(configuration, selectedCommercialCodes);
    if (commercialSelection) result.commercial_selection = commercialSelection;
    return result;
  }

  function buildSelectionPayload(catalog, selectedCodes, commercialSelections) {
    const results = selectedConfigurations(catalog, selectedCodes).map((configuration) =>
      exportResult(
        configuration,
        commercialSelectionInput(commercialSelections, configuration.configuration_code)
      )
    );
    return {
      version: 1,
      export_type: "interactive_configuration_selection",
      as_of: catalog.as_of,
      selection_summary: {
        selected_configuration_count: results.length,
        catalog_configuration_count: catalog.configurations.length
      },
      results
    };
  }

  function renderSelectionJson(catalog, selectedCodes, commercialSelections) {
    return `${JSON.stringify(buildSelectionPayload(catalog, selectedCodes, commercialSelections), null, 2)}\n`;
  }

  function renderCodeList(catalog, selectedCodes) {
    const codes = normalizeSelection(catalog, selectedCodes);
    return codes.length ? `${codes.join("\n")}\n` : "";
  }

  function exportFilename(catalog, selectedCodes, extension) {
    const count = normalizeSelection(catalog, selectedCodes).length;
    const safeDate = String(catalog.as_of || "snapshot").replace(/[^0-9A-Za-z_-]/g, "-");
    return `dacia-configuration-selection-${safeDate}-${count}.${extension}`;
  }

  function formatCatalogPrice(configuration) {
    const price = configuration.catalog_price || {};
    if (price.state !== "recorded") return "brak danych";
    if (pricing) return pricing.formatMoney(price.amount, price.currency_code || "PLN");
    return `${Number(price.amount).toLocaleString("pl-PL")} ${price.currency_code || "PLN"}`;
  }

  function formatSeats(configuration) {
    const seats = configuration.number_of_seats || {};
    return seats.state === "recorded" ? String(seats.value) : "brak danych";
  }

  function equipmentComparisonStatus(configuration, code) {
    const state = configuration && configuration.equipment && configuration.equipment[code];
    if (!state) return "brak wpisu w bazie";
    const status = state.availability_status;
    if (status === "standard") return "seryjne";
    if (status === "not_available") return "niedostępne";
    if (status === "unknown") return "status nieustalony";
    if (status !== "optional") return "brak wpisu w bazie";
    if (!pricing) return "opcjonalne";
    const breakdown = pricing.buildPriceBreakdown(configuration, [code], []);
    const selected = breakdown.selected_equipment && breakdown.selected_equipment[0];
    if (!selected || !selected.components.length) return "opcjonalne — brak powiązania z cennikiem";
    return selected.components.map((component) => {
      const kind = component.kind === "package" ? "pakiet" : "opcja";
      const price = component.amount === null
        ? "cena niepodana w źródle"
        : `+ ${pricing.formatMoney(component.amount, breakdown.currency_code)}`;
      return `${kind}: ${component.name} (${price})`;
    }).join("; ");
  }

  function comparisonEquipmentFacets(catalog, configurations) {
    const facets = (catalog.facets && catalog.facets.equipment || []).filter((facet) =>
      configurations.some((configuration) => Object.prototype.hasOwnProperty.call(configuration.equipment || {}, facet.code))
    );
    return facets.slice().sort((left, right) =>
      categoryLabel(left.category).localeCompare(categoryLabel(right.category), "pl")
      || (pricing ? pricing.equipmentLabel(left.code, left.name) : String(left.name || left.code))
        .localeCompare(pricing ? pricing.equipmentLabel(right.code, right.name) : String(right.name || right.code), "pl")
      || String(left.code).localeCompare(String(right.code))
    );
  }

  function comparisonValueFacets(catalog, configurations) {
    const facets = catalog.facets && catalog.facets.comparison_values || [];
    return facets.filter((facet) =>
      facet.attribute_code !== "number_of_seats"
      && configurations.some((configuration) => Object.prototype.hasOwnProperty.call(configuration.comparison_values || {}, facet.key))
    ).slice().sort((left, right) =>
      categoryLabel(left.category).localeCompare(categoryLabel(right.category), "pl")
      || String(left.label || left.attribute_code).localeCompare(String(right.label || right.attribute_code), "pl")
      || String(left.fuel_type_label || "").localeCompare(String(right.fuel_type_label || ""), "pl")
      || String(left.key).localeCompare(String(right.key))
    );
  }

  function comparisonValueLabel(facet) {
    const label = String(facet.label || facet.attribute_code || facet.key);
    const fuel = String(facet.fuel_type_label || "").trim();
    const cargo = String(facet.cargo_context_label || "").trim();
    const gear = facet.gear_number ? `${facet.gear_number}. bieg` : "";
    return [label, fuel, gear, cargo].filter(Boolean).join(" — ");
  }

  function comparisonValueText(configuration, key) {
    const state = configuration && configuration.comparison_values && configuration.comparison_values[key];
    return state && state.display_value ? state.display_value : "brak wpisu w bazie";
  }

  function sourceTitle(state, missingLabel) {
    if (!state) return missingLabel;
    const source = String(state.source_code || "").trim();
    const date = String(state.observation_date || "").trim();
    const parts = [];
    if (source) parts.push(`Źródło: ${source}`);
    if (date) parts.push(`obserwacja: ${date}`);
    return parts.join("; ");
  }

  function comparisonValueTitle(configuration, key) {
    const state = configuration && configuration.comparison_values && configuration.comparison_values[key];
    return sourceTitle(
      state,
      "Brak rekordu w bazie nie oznacza, że parametr nie występuje w dokumencie źródłowym."
    );
  }

  function comparisonValueOrEquipmentText(configuration, facet) {
    const valueState = configuration && configuration.comparison_values
      && configuration.comparison_values[facet.key];
    if (valueState && valueState.display_value) return valueState.display_value;
    const equipmentState = configuration && configuration.equipment
      && configuration.equipment[facet.attribute_code];
    if (!equipmentState) return "brak wpisu w bazie";
    const status = equipmentState.availability_status;
    if (facet.data_type === "boolean") {
      if (status === "standard") return "tak";
      if (status === "not_available") return "nie";
    }
    // Availability is not a variant/material/design value. For every
    // non-boolean attribute, never substitute any availability state for a
    // source-backed scalar value; leave the scalar explicitly missing.
    return "brak wpisu w bazie";
  }

  function comparisonValueOrEquipmentTitle(configuration, facet) {
    const valueState = configuration && configuration.comparison_values
      && configuration.comparison_values[facet.key];
    if (valueState) return sourceTitle(valueState, "");
    const equipmentState = configuration && configuration.equipment
      && configuration.equipment[facet.attribute_code];
    return sourceTitle(equipmentState, "Brak rekordu dostępności wyposażenia w bazie.");
  }

  function equipmentComparisonValue(configuration, facet) {
    const state = configuration && configuration.equipment && configuration.equipment[facet.code];
    if (!state) return "brak wpisu w bazie";
    if (facet.data_type !== "boolean") return "brak wpisu w bazie";
    if (state.availability_status === "standard") return "tak";
    if (state.availability_status === "not_available") return "nie";
    if (state.availability_status === "optional") return "opcjonalne";
    if (state.availability_status === "unknown") return "status nieustalony";
    return "brak wpisu w bazie";
  }

  function equipmentComparisonTitle(configuration, code) {
    const state = configuration && configuration.equipment && configuration.equipment[code];
    return sourceTitle(
      state,
      "Brak rekordu dostępności wyposażenia w bazie."
    );
  }

  function comparisonRows(catalog, selectedCodes, equipmentCodes) {
    const configurations = selectedConfigurations(catalog, selectedCodes);
    const equipment = [...new Set((equipmentCodes || []).map(String).filter(Boolean))];
    const rows = [
      { key: "model", category: "Dane podstawowe", label: "Model", values: configurations.map((item) => item.model_name) },
      { key: "version", category: "Dane podstawowe", label: "Wersja", values: configurations.map((item) => item.version_name) },
      { key: "powertrain", category: "Dane podstawowe", label: "Silnik / napęd", values: configurations.map((item) => item.powertrain_label) },
      { key: "transmission", category: "Dane podstawowe", label: "Skrzynia biegów", values: configurations.map((item) => item.transmission_type === "automatic" ? "automatyczna" : item.transmission_type === "manual" ? "manualna" : item.transmission_type) },
      { key: "catalog_price", category: "Dane podstawowe", label: "Cena katalogowa", values: configurations.map(formatCatalogPrice) },
      { key: "seats", category: "Dane podstawowe", label: "Liczba miejsc", values: configurations.map(formatSeats) }
    ];

    if (equipment.length && pricing) {
      rows.push({
        key: "configured_price", category: "Dane podstawowe", label: "Cena z wybranym wyposażeniem",
        values: configurations.map((item) => {
          const breakdown = pricing.buildPriceBreakdown(item, equipment, []);
          if (breakdown.total_amount === null) return "brak danych";
          const amount = pricing.formatMoney(breakdown.total_amount, breakdown.currency_code);
          return breakdown.total_is_complete ? amount : `od ${amount}`;
        })
      });
    }

    const valueFacets = comparisonValueFacets(catalog, configurations);
    const valueAttributeCodes = new Set(valueFacets.map((facet) => facet.attribute_code));
    for (const facet of valueFacets) {
      rows.push({
        key: `value:${facet.key}`,
        category: categoryLabel(facet.category),
        label: comparisonValueLabel(facet),
        values: configurations.map((item) => comparisonValueOrEquipmentText(item, facet)),
        titles: configurations.map((item) => comparisonValueOrEquipmentTitle(item, facet)),
        comparison_value_key: facet.key
      });
    }

    // Availability and scalar observations describe the same canonical
    // parameter. Render one row, using the exact scalar value when present
    // and only a meaningful availability fallback when no scalar exists.
    for (const facet of comparisonEquipmentFacets(catalog, configurations)) {
      if (valueAttributeCodes.has(facet.code)) continue;
      rows.push({
        key: `equipment:${facet.code}`,
        category: categoryLabel(facet.category),
        label: pricing ? pricing.equipmentLabel(facet.code, facet.name) : String(facet.name || facet.code),
        values: configurations.map((item) => equipmentComparisonValue(item, facet)),
        titles: configurations.map((item) => equipmentComparisonTitle(item, facet.code)),
        equipment_code: facet.code
      });
    }
    const categoryOrder = (left, right) => {
      const leftCategory = String(left.category || "Pozostałe");
      const rightCategory = String(right.category || "Pozostałe");
      if (leftCategory === "Dane podstawowe") return rightCategory === "Dane podstawowe" ? 0 : -1;
      if (rightCategory === "Dane podstawowe") return 1;
      return categoryLabel(leftCategory).localeCompare(categoryLabel(rightCategory), "pl")
        || String(left.label || left.key).localeCompare(String(right.label || right.key), "pl")
        || String(left.key).localeCompare(String(right.key), "pl");
    };
    rows.sort(categoryOrder);
    return { configurations, rows };
  }

  function escapeHtml(value) {
    return String(value).replaceAll("&", "&amp;").replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;").replaceAll('"', "&quot;").replaceAll("'", "&#39;");
  }

  function comparisonThumbnail(configuration) {
    const thumbnailApi = typeof globalThis !== "undefined"
      ? globalThis.DkbConfigurationShortlistV12
      : null;
    if (!thumbnailApi || typeof thumbnailApi.modelThumbnailMarkup !== "function") return "";
    return `<span class="comparison-model-thumbnail">${thumbnailApi.modelThumbnailMarkup(
      configuration, configuration.version_name
    )}</span>`;
  }

  function rowIsDifferent(values) {
    return new Set(values.map((value) => String(value).trim())).size > 1;
  }

  function applyDifferenceFilter(table, onlyDifferences) {
    if (!table) return;
    const dataRows = [...table.querySelectorAll("tr.comparison-data-row")];
    for (const row of dataRows) {
      row.hidden = Boolean(onlyDifferences && row.dataset.different !== "true");
    }
    for (const heading of table.querySelectorAll("tr.comparison-category-row")) {
      const category = heading.dataset.category;
      heading.hidden = !dataRows.some((row) => row.dataset.category === category && !row.hidden);
    }
    table.classList.toggle("differences-only", Boolean(onlyDifferences));
  }

  function renderComparison(catalog, selectedCodes, equipmentCodes, table, options) {
    const comparison = comparisonRows(catalog, selectedCodes, equipmentCodes);
    if (comparison.configurations.length < 2) {
      table.innerHTML = "";
      return comparison;
    }
    const header = comparison.configurations.map((configuration) => {
      const transmission = configuration.transmission_type === "automatic" ? "automatyczna" : configuration.transmission_type === "manual" ? "manualna" : configuration.transmission_type;
      return `<th scope="col">${comparisonThumbnail(configuration)}<strong>${escapeHtml(configuration.model_name)}</strong><span class="comparison-version">${escapeHtml(configuration.version_name)} · ${escapeHtml(configuration.powertrain_label)} · ${escapeHtml(transmission)}</span></th>`;
    }).join("");
    const body = [];
    let currentCategory = null;
    for (const row of comparison.rows) {
      if (row.category !== currentCategory) {
        currentCategory = row.category;
        body.push(`<tr class="comparison-category-row" data-category="${escapeHtml(currentCategory)}"><th scope="rowgroup">${escapeHtml(currentCategory)}</th><td colspan="${comparison.configurations.length}" aria-hidden="true"></td></tr>`);
      }
      const distinct = rowIsDifferent(row.values);
      const values = row.values.map((value, index) => {
        const title = row.titles && row.titles[index] ? String(row.titles[index]) : "";
        const note = title
          ? `<span class="comparison-source-note" tabindex="0" title="${escapeHtml(title)}" aria-label="${escapeHtml(title)}">i</span>`
          : "";
        return `<td${distinct ? ' class="is-different"' : ""}>${escapeHtml(value)}${note}</td>`;
      }).join("");
      body.push(`<tr class="comparison-data-row" data-category="${escapeHtml(currentCategory)}" data-different="${distinct ? "true" : "false"}"><th scope="row">${escapeHtml(row.label)}</th>${values}</tr>`);
    }
    table.innerHTML = `<thead><tr><th scope="col">Parametr</th>${header}</tr></thead><tbody>${body.join("")}</tbody>`;
    const thumbnailApi = typeof globalThis !== "undefined" ? globalThis.DkbConfigurationShortlistV12 : null;
    if (thumbnailApi && typeof thumbnailApi.activateModelPhotos === "function") thumbnailApi.activateModelPhotos(table);
    applyDifferenceFilter(table, options && options.onlyDifferences);
    return comparison;
  }

  function decorateCards(results, selected) {
    for (const card of results.querySelectorAll(".result-card")) {
      const codeElement = card.querySelector(".configuration-code");
      const code = card.dataset.configurationCode || (codeElement ? codeElement.textContent.trim() : "");
      if (!code) continue;
      card.dataset.configurationCode = code;
      let toggle = card.querySelector(".configuration-select");
      if (!toggle) {
        const label = document.createElement("label");
        label.className = "selection-toggle";
        toggle = document.createElement("input");
        toggle.className = "configuration-select";
        toggle.type = "checkbox";
        toggle.value = code;
        toggle.setAttribute("aria-label", `Wybierz konfigurację ${code}`);
        label.append(toggle, document.createTextNode(" Wybierz do porównania"));
        const hero = card.querySelector(".result-card-hero");
        if (hero && hero.nextSibling) card.insertBefore(label, hero.nextSibling);
        else if (hero) card.append(label);
        else card.prepend(label);
      }
      toggle.checked = selected.has(code);
    }
  }

  function visibleCodes(results) {
    return [...results.querySelectorAll(".result-card[data-configuration-code]")]
      .map((card) => card.dataset.configurationCode).filter(Boolean);
  }

  function downloadText(filename, content, mimeType) {
    const blob = new Blob([content], { type: mimeType });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = filename;
    document.body.append(link);
    link.click();
    link.remove();
    URL.revokeObjectURL(url);
  }

  function renderSelectionSummary(catalog, selected, list, count, buttons) {
    const ordered = normalizeSelection(catalog, selected);
    count.textContent = ordered.length;
    list.replaceChildren();
    const byCode = configurationMap(catalog);
    for (const code of ordered) {
      const configuration = byCode.get(code);
      const item = document.createElement("li");
      const text = document.createElement("span");
      text.textContent = `${configuration.model_name} ${configuration.version_name} · ${configuration.powertrain_label}`;
      const remove = document.createElement("button");
      remove.type = "button";
      remove.className = "remove-selection";
      remove.dataset.configurationCode = code;
      remove.textContent = "Usuń";
      item.append(text, remove);
      list.append(item);
    }
    const disabled = ordered.length === 0;
    buttons.clear.disabled = disabled;
    buttons.json.disabled = disabled;
    buttons.codes.disabled = disabled;
    buttons.compare.disabled = ordered.length < 2;
    buttons.compare.textContent = ordered.length >= 2 ? `Porównaj wybrane (${ordered.length})` : "Porównaj wybrane";
  }

  function initialize() {
    const catalogElement = document.querySelector("#configuration-catalog");
    const results = document.querySelector("#results");
    const panel = document.querySelector("#selection-panel");
    if (!catalogElement || !results || !panel) return;

    const catalog = JSON.parse(catalogElement.textContent);
    if (pricing) pricing.setEquipmentLabels(catalog.interface_labels?.equipment_pl || {});
    const selected = new Set();
    let storage = null;
    try {
      storage = typeof sessionStorage !== "undefined" ? sessionStorage : null;
    } catch (_error) {
      storage = null;
    }
    const commercialSelections = commercialSelectionStateMap(
      catalog,
      readCommercialSelectionStorage(catalog, storage)
    );
    const count = document.querySelector("#selected-count");
    const list = document.querySelector("#selected-list");
    const comparisonPanel = document.querySelector("#comparison-panel");
    const comparisonTable = document.querySelector("#comparison-table");
    const differencesOnly = document.querySelector("#comparison-differences-only");
    const buttons = {
      selectVisible: document.querySelector("#select-visible"),
      clear: document.querySelector("#clear-selection"),
      compare: document.querySelector("#compare-selection"),
      closeComparison: document.querySelector("#close-comparison"),
      json: document.querySelector("#download-selection-json"),
      codes: document.querySelector("#download-selection-codes")
    };

    const orderedSelection = () => normalizeSelection(catalog, selected);
    const persistCommercialSelections = () =>
      writeCommercialSelectionStorage(catalog, commercialSelections, storage);
    const selectedEquipment = () => [...(document.querySelector("#required-equipment")?.selectedOptions || [])].map((option) => option.value);
    const refreshComparison = () => {
      if (!comparisonPanel || comparisonPanel.hidden) return;
      renderComparison(catalog, selected, selectedEquipment(), comparisonTable, { onlyDifferences: Boolean(differencesOnly && differencesOnly.checked) });
    };
    const sync = () => {
      decorateCards(results, selected);
      renderSelectionSummary(catalog, selected, list, count, buttons);
      if (orderedSelection().length < 2 && comparisonPanel) comparisonPanel.hidden = true;
      refreshComparison();
    };

    let commercialSyncScheduled = false;
    const syncCommercialControls = () => {
      if (commercialSyncScheduled) return;
      commercialSyncScheduled = true;
      setTimeout(() => {
        commercialSyncScheduled = false;
        for (const commercialPanel of results.querySelectorAll(".commercial-choice-panel")) {
          const code = commercialPanel.dataset.configurationCode || "";
          const desired = commercialSelections.get(code) || new Set();
          const mismatch = [...commercialPanel.querySelectorAll("[data-commercial-choice]")]
            .find((input) => input.checked !== desired.has(input.dataset.commercialChoice));
          if (!mismatch) continue;
          mismatch.checked = desired.has(mismatch.dataset.commercialChoice);
          mismatch.dispatchEvent(new Event("change", { bubbles: true }));
          syncCommercialControls();
          break;
        }
      }, 0);
    };

    results.addEventListener("dkb:results-rendered", () => {
      sync();
      syncCommercialControls();
    });
    sync();
    syncCommercialControls();

    document.addEventListener("change", (event) => {
      const input = event.target.closest && event.target.closest("[data-commercial-choice]");
      if (!input) return;
      const commercialPanel = input.closest(".commercial-choice-panel");
      const code = commercialPanel && commercialPanel.dataset.configurationCode;
      if (!code) return;
      const state = commercialSelections.get(code) || new Set();
      if (input.checked) state.add(input.dataset.commercialChoice);
      else state.delete(input.dataset.commercialChoice);
      if (state.size) commercialSelections.set(code, state);
      else commercialSelections.delete(code);
      persistCommercialSelections();
    }, true);

    results.addEventListener("change", (event) => {
      const toggle = event.target.closest(".configuration-select");
      if (!toggle) return;
      if (toggle.checked) selected.add(toggle.value); else selected.delete(toggle.value);
      sync();
    });

    buttons.selectVisible.addEventListener("click", () => {
      const combined = unionSelection(catalog, selected, visibleCodes(results));
      selected.clear();
      for (const code of combined) selected.add(code);
      sync();
    });
    buttons.clear.addEventListener("click", () => {
      selected.clear();
      sync();
    });
    buttons.compare.addEventListener("click", () => {
      if (orderedSelection().length < 2) return;
      comparisonPanel.hidden = false;
      renderComparison(catalog, selected, selectedEquipment(), comparisonTable, { onlyDifferences: Boolean(differencesOnly && differencesOnly.checked) });
      comparisonPanel.scrollIntoView({ behavior: "smooth", block: "start" });
    });
    buttons.closeComparison.addEventListener("click", () => { comparisonPanel.hidden = true; });

    list.addEventListener("click", (event) => {
      const remove = event.target.closest(".remove-selection");
      if (!remove) return;
      selected.delete(remove.dataset.configurationCode);
      sync();
    });
    document.addEventListener("change", (event) => {
      if (event.target.matches("#required-equipment, #comparison-differences-only")) refreshComparison();
    });
    document.querySelector("#reset")?.addEventListener("click", () => {
      commercialSelections.clear();
      persistCommercialSelections();
      setTimeout(syncCommercialControls, 0);
    });

    buttons.json.addEventListener("click", () => {
      const codes = orderedSelection();
      const commercial = commercialSelectionSnapshot(catalog, commercialSelections, codes);
      downloadText(
        exportFilename(catalog, codes, "json"),
        renderSelectionJson(catalog, codes, commercial),
        "application/json;charset=utf-8"
      );
    });
    buttons.codes.addEventListener("click", () => {
      const codes = orderedSelection();
      downloadText(exportFilename(catalog, codes, "txt"), renderCodeList(catalog, codes), "text/plain;charset=utf-8");
    });
  }

  if (typeof document !== "undefined") {
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", initialize);
    else initialize();
  }

  return {
    COMMERCIAL_SELECTION_STORAGE_KEY,
    normalizeSelection, unionSelection, removeSelection, selectedConfigurations,
    commercialSelectionCodes, normalizeCommercialSelectionState,
    commercialSelectionStateMap, commercialSelectionSnapshot,
    readCommercialSelectionStorage, writeCommercialSelectionStorage,
    commercialSelectionExport,
    buildSelectionPayload, renderSelectionJson, renderCodeList, exportFilename,
    comparisonRows, comparisonValueFacets, comparisonValueLabel, comparisonValueText, comparisonValueTitle, comparisonEquipmentFacets, equipmentComparisonStatus, equipmentComparisonTitle,
    renderComparison, comparisonThumbnail, applyDifferenceFilter, rowIsDifferent, categoryLabel
  };
});

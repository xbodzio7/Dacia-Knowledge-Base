(function (root, factory) {
  "use strict";
  const api = factory();
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  root.DkbConfigurationShortlist = api;
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";

  const AVAILABLE = new Set(["standard", "optional"]);

  function unique(values) {
    return [...new Set((values || []).map(String).map((value) => value.trim()).filter(Boolean))].sort();
  }

  function normalizeCriteria(criteria) {
    const standard = unique(criteria && criteria.required_standard_equipment);
    const standardSet = new Set(standard);
    const seatsValue = criteria && criteria.seats;
    const seats = unique(Array.isArray(seatsValue) ? seatsValue : (seatsValue === null || seatsValue === undefined || seatsValue === "" ? [] : [seatsValue]))
      .map(Number).filter(Number.isFinite);
    const seatsMode = criteria && criteria.seats_mode === "minimum" ? "minimum" : "any";
    const minimum = criteria && criteria.minimum_price_pln;
    const maximum = criteria && criteria.maximum_price_pln;
    return {
      models: unique(criteria && criteria.models),
      versions: unique(criteria && criteria.versions),
      transmissions: unique(criteria && criteria.transmissions),
      powertrains: unique(criteria && criteria.powertrains),
      fuel_types: unique(criteria && criteria.fuel_types),
      minimum_price_pln: minimum === null || minimum === undefined || minimum === "" ? null : Number(minimum),
      maximum_price_pln: maximum === null || maximum === undefined || maximum === "" ? null : Number(maximum),
      seats,
      seats_mode: seatsMode,
      required_equipment: unique(criteria && criteria.required_equipment).filter((code) => !standardSet.has(code)),
      required_standard_equipment: standard,
      search: String(criteria && criteria.search || "").trim().toLocaleLowerCase("pl")
    };
  }

  function configurationSearchText(configuration) {
    return [
      configuration.configuration_code,
      configuration.display_name,
      configuration.model_code,
      configuration.model_name,
      configuration.version_code,
      configuration.version_name,
      configuration.powertrain_label,
      configuration.powertrain_code,
      configuration.transmission_type
    ].join(" ").toLocaleLowerCase("pl");
  }

  function effectiveFuelTypeCode(configuration) {
    const explicit = String(configuration && configuration.fuel_type_code || "").trim();
    if (explicit) return explicit;
    // The MY26 catalogue renamed the previously documented LPG/petrol
    // hybrid-G 150 4x4 to tribrid 150 4x4; preserve the fuel-filter match
    // without fabricating a missing source observation in the displayed data.
    const powertrain = String(configuration && (configuration.powertrain_code || configuration.powertrain_label) || "");
    return /^tribrid(?:\\s|$)/i.test(powertrain) ? "lpg_petrol" : "";
  }

  function matchesFuelTypes(configuration, fuelTypes) {
    const selected = unique(fuelTypes);
    return !selected.length || selected.includes(effectiveFuelTypeCode(configuration));
  }

  function selectedSeatValues(element) {
    return element ? [...element.querySelectorAll('input[type="checkbox"]:checked')].map((input) => input.value) : [];
  }

  function setSelectedSeats(element, values) {
    if (!element) return;
    const wanted = new Set((values || []).map(String));
    for (const input of element.querySelectorAll('input[type="checkbox"]')) input.checked = wanted.has(input.value);
  }

  function seatOptionMarkup(values) {
    return (values || []).map((value) =>
      `<label class="seat-choice"><input type="checkbox" name="seats" value="${escapeHtml(value)}"><span>${escapeHtml(value)} miejsc</span></label>`
    ).join("");
  }

  function equipmentAvailable(configuration, code) {
    const state = configuration && configuration.equipment && configuration.equipment[code];
    return Boolean(state && AVAILABLE.has(state.availability_status));
  }

  function evaluate(configuration, rawCriteria) {
    const criteria = normalizeCriteria(rawCriteria || {});
    const reasons = new Set();
    if (criteria.models.length && !criteria.models.includes(configuration.model_code)) reasons.add("model");
    if (criteria.versions.length && !criteria.versions.includes(configuration.version_code)) reasons.add("version");
    if (criteria.transmissions.length && !criteria.transmissions.includes(configuration.transmission_type)) reasons.add("transmission");
    if (criteria.powertrains.length && !criteria.powertrains.some((phrase) =>
      String(configuration.powertrain_code || configuration.powertrain_label).toLocaleLowerCase("pl").includes(phrase.toLocaleLowerCase("pl")))) {
      reasons.add("powertrain");
    }
    if (!matchesFuelTypes(configuration, criteria.fuel_types)) {
      reasons.add("fuel_type");
    }
    if (criteria.search && !configurationSearchText(configuration).includes(criteria.search)) reasons.add("search");

    const price = configuration.catalog_price;
    const amount = price.state === "recorded" ? Number(price.amount) : null;
    if (criteria.minimum_price_pln !== null) {
      if (amount === null) reasons.add("price_missing");
      else if (amount < criteria.minimum_price_pln) reasons.add("price_below_minimum");
    }
    if (criteria.maximum_price_pln !== null) {
      if (amount === null) reasons.add("price_missing");
      else if (amount > criteria.maximum_price_pln) reasons.add("price_above_maximum");
    }

    const seats = configuration.number_of_seats;
    if (criteria.seats.length) {
      if (seats.state !== "recorded") reasons.add("number_of_seats_missing");
      else if (criteria.seats_mode === "minimum"
        ? Number(seats.value) < Math.min(...criteria.seats)
        : !criteria.seats.includes(Number(seats.value))) reasons.add("number_of_seats");
    }

    for (const code of criteria.required_equipment) {
      const state = configuration.equipment[code];
      if (!state) reasons.add(`equipment_missing:${code}`);
      else if (!AVAILABLE.has(state.availability_status)) reasons.add(`equipment_not_available:${code}`);
    }
    for (const code of criteria.required_standard_equipment) {
      const state = configuration.equipment[code];
      if (!state) reasons.add(`equipment_missing:${code}`);
      else if (state.availability_status !== "standard") reasons.add(`equipment_not_standard:${code}`);
    }
    return [...reasons].sort();
  }

  function sortConfigurations(left, right) {
    const leftMissing = left.catalog_price.state !== "recorded";
    const rightMissing = right.catalog_price.state !== "recorded";
    if (leftMissing !== rightMissing) return leftMissing ? 1 : -1;
    if (!leftMissing) {
      const delta = Number(left.catalog_price.amount) - Number(right.catalog_price.amount);
      if (delta) return delta;
    }
    return left.model_code.localeCompare(right.model_code)
      || left.version_code.localeCompare(right.version_code)
      || left.configuration_code.localeCompare(right.configuration_code);
  }

  function filterCatalog(catalog, rawCriteria) {
    const criteria = normalizeCriteria(rawCriteria || {});
    const exclusionReasonCounts = {};
    const requiredEquipmentMissing = {};
    let catalogPriceMissing = 0;
    let numberOfSeatsMissing = 0;
    const results = [];

    for (const configuration of catalog.configurations) {
      if (configuration.catalog_price.state !== "recorded") catalogPriceMissing += 1;
      if (configuration.number_of_seats.state !== "recorded") numberOfSeatsMissing += 1;
      for (const code of [...criteria.required_equipment, ...criteria.required_standard_equipment]) {
        if (!configuration.equipment[code]) {
          requiredEquipmentMissing[code] = (requiredEquipmentMissing[code] || 0) + 1;
        }
      }
      const reasons = evaluate(configuration, criteria);
      for (const reason of reasons) exclusionReasonCounts[reason] = (exclusionReasonCounts[reason] || 0) + 1;
      if (!reasons.length) results.push(configuration);
    }
    results.sort(sortConfigurations);
    return {
      criteria,
      results,
      summary: {
        active_configurations: catalog.configurations.length,
        matched_configurations: results.length,
        excluded_configurations: catalog.configurations.length - results.length,
        exclusion_reason_counts: Object.fromEntries(Object.entries(exclusionReasonCounts).sort()),
        data_unknowns: {
          catalog_price_missing: catalogPriceMissing,
          number_of_seats_missing: numberOfSeatsMissing,
          required_equipment_missing: Object.fromEntries(Object.entries(requiredEquipmentMissing).sort())
        }
      }
    };
  }

  function criteriaWithoutEquipment(rawCriteria) {
    const criteria = normalizeCriteria(rawCriteria || {});
    return { ...criteria, required_equipment: [], required_standard_equipment: [] };
  }

  function equipmentCoverage(configurations, code) {
    const coverage = { total: 0, available: 0, standard: 0, optional: 0, not_available: 0, unknown: 0, missing: 0 };
    for (const configuration of configurations || []) {
      coverage.total += 1;
      const state = configuration && configuration.equipment && configuration.equipment[code];
      if (!state) {
        coverage.missing += 1;
        continue;
      }
      const status = state.availability_status;
      if (status === "standard") {
        coverage.available += 1;
        coverage.standard += 1;
      } else if (status === "optional") {
        coverage.available += 1;
        coverage.optional += 1;
      } else if (status === "not_available") {
        coverage.not_available += 1;
      } else {
        coverage.unknown += 1;
      }
    }
    return coverage;
  }

  function equipmentCodes(configurations) {
    const codes = new Set();
    for (const configuration of configurations || []) {
      for (const code of Object.keys(configuration.equipment || {})) codes.add(code);
    }
    return [...codes].sort();
  }

  function differentiatingEquipmentCodes(configurations) {
    const items = configurations || [];
    if (items.length < 2) return [];
    return equipmentCodes(items).filter((code) => {
      const coverage = equipmentCoverage(items, code);
      const excluded = coverage.not_available + coverage.unknown + coverage.missing;
      return coverage.available > 0 && excluded > 0;
    });
  }

  function availableEquipmentCodes(configurations) {
    const items = configurations || [];
    return equipmentCodes(items).filter((code) =>
      equipmentCoverage(items, code).available > 0
    );
  }

  function reconcileEquipmentSelection(catalog, rawCriteria) {
    const criteria = normalizeCriteria(rawCriteria || {});
    const baseCriteria = criteriaWithoutEquipment(criteria);
    const baseResults = catalog.configurations
      .filter((configuration) => evaluate(configuration, baseCriteria).length === 0)
      .sort(sortConfigurations);
    const requested = criteria.required_equipment;
    const compatible = baseResults.filter((configuration) =>
      requested.every((code) => equipmentAvailable(configuration, code))
    );
    const selectionConflict = requested.length > 0 && compatible.length === 0;

    if (!baseResults.length || selectionConflict) {
      return {
        base_match_count: baseResults.length,
        compatible_match_count: compatible.length,
        selected_equipment: requested,
        removed_equipment: [],
        available_equipment: requested,
        addable_equipment: [],
        differentiating_equipment: [],
        facet_coverage: {},
        selection_conflict: selectionConflict,
        compatible_configurations: compatible
      };
    }

    const available = availableEquipmentCodes(compatible);
    const differentiating = differentiatingEquipmentCodes(compatible);
    const addable = available.filter((code) => !requested.includes(code));
    const visible = new Set([...requested, ...addable]);
    const coverage = {};
    for (const code of visible) coverage[code] = equipmentCoverage(compatible, code);
    return {
      base_match_count: baseResults.length,
      compatible_match_count: compatible.length,
      selected_equipment: requested,
      removed_equipment: [],
      available_equipment: [...visible].sort(),
      addable_equipment: addable,
      differentiating_equipment: differentiating,
      facet_coverage: Object.fromEntries(Object.entries(coverage).sort()),
      selection_conflict: false,
      compatible_configurations: compatible
    };
  }

  function selectedValues(element) {
    return element ? [...element.selectedOptions].map((option) => option.value) : [];
  }

  function setSelected(element, values) {
    if (!element) return;
    const wanted = new Set(values || []);
    for (const option of element.options) option.selected = wanted.has(option.value);
  }

  function escapeHtml(value) {
    return String(value)
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;")
      .replaceAll("'", "&#39;");
  }

  function optionMarkup(items, valueKey, label) {
    return items.map((item) => {
      const value = typeof item === "string" ? item : item[valueKey];
      const text = typeof item === "string" ? item : label(item);
      return `<option value="${escapeHtml(value)}">${escapeHtml(text)}</option>`;
    }).join("");
  }

  function priceText(price) {
    if (price.state !== "recorded") return "Cena: brak danych";
    return `${Number(price.amount).toLocaleString("pl-PL")} ${price.currency_code}`;
  }

  function seatsText(seats) {
    return seats.state === "recorded" ? `${seats.value} miejsc` : "Liczba miejsc: brak danych";
  }

  function modelThumbnailMarkup(item) {
    const media = item && item.model_media || {};
    const alt = `${item.model_name || "Dacia"} ${item.version_name || ""}`.trim();
    const fallback = `<svg viewBox="0 0 800 450" role="img" aria-label="${escapeHtml(alt)}">
      <rect width="800" height="450" rx="32" fill="#eef2ed"></rect>
      <path d="M120 292h560l-42-94c-13-29-42-48-74-48H315c-38 0-70 22-83 58l-29 77-83 7z" fill="#cbd5cb"></path>
      <path d="M267 163h278c24 0 45 14 55 36l25 56H205l30-69c6-14 17-23 32-23z" fill="#83958a"></path>
      <circle cx="250" cy="303" r="56" fill="#34433a"></circle><circle cx="250" cy="303" r="25" fill="#d9dfd9"></circle>
      <circle cx="574" cy="303" r="56" fill="#34433a"></circle><circle cx="574" cy="303" r="25" fill="#d9dfd9"></circle>
      <text x="400" y="405" text-anchor="middle" font-size="28" fill="#34433a">${escapeHtml(item.model_name || "Dacia")}</text>
    </svg>`;
    if (media.image_data_uri) {
      return `<img src="${escapeHtml(media.image_data_uri)}" alt="${escapeHtml(alt)}" loading="lazy">`;
    }
    if (media.image_url) {
      return `<span class="model-photo-frame" data-model-photo>
        <img class="model-photo" src="${escapeHtml(media.image_url)}" alt="${escapeHtml(alt)}" loading="lazy" referrerpolicy="no-referrer">
        <span class="model-photo-fallback" hidden>${fallback}</span>
      </span>`;
    }
    return fallback;
  }

  function activateModelPhotos(root) {
    if (!root) return;
    for (const frame of root.querySelectorAll("[data-model-photo]")) {
      if (frame.dataset.photoBound === "true") continue;
      frame.dataset.photoBound = "true";
      const image = frame.querySelector("img.model-photo");
      const fallback = frame.querySelector(".model-photo-fallback");
      if (!image || !fallback) continue;
      const settle = () => {
        const loaded = image.naturalWidth > 0;
        image.hidden = !loaded;
        fallback.hidden = loaded;
      };
      image.addEventListener("load", settle);
      image.addEventListener("error", settle);
      if (image.complete) settle();
    }
  }

  function renderResults(container, outcome) {
    if (!outcome.results.length) {
      container.innerHTML = '<p class="empty">Żadna konfiguracja nie spełnia wszystkich kryteriów.</p>';
      return;
    }
    container.innerHTML = outcome.results.map((item) => {
      const price = item.catalog_price;
      const seats = item.number_of_seats;
      const priceSource = price.state === "recorded"
        ? `${price.price_date} · ${price.source_code}` : "brak źródłowego rekordu ceny";
      const seatsSource = seats.state === "recorded"
        ? `${seats.observation_date} · ${seats.source_code}` : "brak źródłowego rekordu liczby miejsc";
      const transmissionLabel = item.transmission_type === "automatic"
        ? "automatyczna"
        : item.transmission_type === "manual" ? "manualna" : item.transmission_type;
      return `<article class="result-card" data-configuration-code="${escapeHtml(item.configuration_code)}">
        <div class="result-card-hero">
          <div class="model-thumbnail-host" data-model-code="${escapeHtml(item.model_code)}" data-model-name="${escapeHtml(item.model_name)}" data-version-name="${escapeHtml(item.version_name)}">${modelThumbnailMarkup(item)}</div>
          <div class="result-card-title">
            <p class="result-model-name">${escapeHtml(item.model_name)}</p>
            <h3>${escapeHtml(item.version_name)}</h3>
            <p class="result-variant-name">${escapeHtml(item.powertrain_label)} · skrzynia ${escapeHtml(transmissionLabel)}</p>
          </div>
        </div>
        <p class="configuration-code" hidden>${escapeHtml(item.configuration_code)}</p>
        <div class="result-price">${escapeHtml(priceText(price))}</div>
        <dl>
          <div><dt>Napęd</dt><dd>${escapeHtml(item.powertrain_label)}</dd></div>
          <div><dt>Skrzynia</dt><dd>${escapeHtml(transmissionLabel)}</dd></div>
          <div><dt>Miejsca</dt><dd>${escapeHtml(seatsText(seats))}</dd></div>
        </dl>
        <details><summary>Proweniencja</summary>
          <p>Kod techniczny: ${escapeHtml(item.configuration_code)}</p>
          <p>Cena: ${escapeHtml(priceSource)}</p>
          <p>Miejsca: ${escapeHtml(seatsSource)}</p>
        </details>
      </article>`;
    }).join("");
    activateModelPhotos(container);
  }

  function setText(selector, value) {
    const element = document.querySelector(selector);
    if (element) element.textContent = value;
  }

  function renderSummary(outcome) {
    const summary = outcome.summary;
    setText("#matched-count", summary.matched_configurations);
    setText("#excluded-count", summary.excluded_configurations);
    setText("#missing-price-count", summary.data_unknowns.catalog_price_missing);
    setText("#missing-seats-count", summary.data_unknowns.number_of_seats_missing);
  }

  function modelOptionLabel(item) {
    return String(item.name || item.code || "");
  }

  function versionOptionLabel(item) {
    return String(item.name || item.code || "");
  }

  function versionsForModels(versions, modelCodes, configurations, fuelTypes) {
    const wanted = new Set(modelCodes || []);
    if (!wanted.size) return [];
    const selectedFuels = new Set(fuelTypes || []);
    const compatibleVersions = selectedFuels.size
      ? new Set((configurations || [])
        .filter((item) => wanted.has(item.model_code) && matchesFuelTypes(item, [...selectedFuels]))
        .map((item) => item.version_code))
      : null;
    return (versions || []).filter((item) =>
      wanted.has(item.model_code) && (!compatibleVersions || compatibleVersions.has(item.code))
    );
  }

  function powertrainsForSelection(configurations, modelCodes, versionCodes, fuelTypes) {
    const models = new Set(modelCodes || []);
    const versions = new Set(versionCodes || []);
    const fuels = new Set(fuelTypes || []);
    return unique((configurations || [])
      .filter((item) => (!models.size || models.has(item.model_code))
        && (!versions.size || versions.has(item.version_code))
        && matchesFuelTypes(item, [...fuels])
      )
      .map((item) => item.powertrain_code || item.powertrain_label));
  }

  function populatePowertrains(catalog, selectedPowertrains) {
    const select = document.querySelector("#powertrains");
    const compatible = powertrainsForSelection(
      catalog.configurations,
      selectedValues(document.querySelector("#models")),
      selectedVersionCodes(document.querySelector("#versions")),
      selectedValues(document.querySelector("#fuel-types"))
    );
    const labels = new Map((catalog.facets.powertrains || []).map((item) => [item.code, item.name]));
    select.innerHTML = optionMarkup(
      compatible.map((code) => ({code, name: labels.get(code) || code})),
      "code",
      (item) => item.name
    );
    setSelected(select, (selectedPowertrains || []).filter((item) => compatible.includes(item)));
    select.disabled = compatible.length === 0;
  }

  function versionGroupKey(item) {
    return String(item && (item.name || item.code) || "")
      .trim().toLocaleLowerCase("pl");
  }

  function versionGroupsForModels(versions, modelCodes) {
    const grouped = new Map();
    for (const item of versionsForModels(versions, modelCodes)) {
      const key = versionGroupKey(item);
      if (!key) continue;
      if (!grouped.has(key)) {
        grouped.set(key, {
code: `grade:${key}`,
name: versionOptionLabel(item),
version_codes: [],
model_codes: []
        });
      }
      const group = grouped.get(key);
      group.version_codes.push(String(item.code));
      group.model_codes.push(String(item.model_code));
    }
    return [...grouped.values()].map((group) => ({
      ...group,
      version_codes: unique(group.version_codes),
      model_codes: unique(group.model_codes)
    })).sort((left, right) =>
      left.name.localeCompare(right.name, "pl") || left.code.localeCompare(right.code)
    );
  }

  function optionVersionCodes(option) {
    if (!option) return [];
    const encoded = option.dataset.versionCodes;
    if (!encoded) return option.value ? [option.value] : [];
    try {
      const parsed = JSON.parse(encoded);
      return Array.isArray(parsed) ? unique(parsed) : [];
    } catch (_error) {
      return [];
    }
  }

  function selectedVersionCodes(select) {
    return unique([...(select ? select.selectedOptions : [])]
      .flatMap((option) => optionVersionCodes(option)));
  }

  function setSelectedVersionCodes(select, versionCodes) {
    if (!select) return;
    const wanted = new Set(versionCodes || []);
    for (const option of select.options) {
      const codes = optionVersionCodes(option);
      option.selected = codes.some((code) => wanted.has(code));
    }
  }

  function versionGroupMarkup(items) {
    return items.map((item) =>
      `<option value="${escapeHtml(item.code)}" data-version-codes="${escapeHtml(JSON.stringify(item.version_codes))}">${escapeHtml(item.name)}</option>`
    ).join("");
  }

  function populateVersions(catalog, modelCodes, selectedVersions, fuelTypes) {
    const select = document.querySelector("#versions");
    const field = document.querySelector("#versions-field");
    const versions = versionsForModels(catalog.facets.versions, modelCodes, catalog.configurations,
      fuelTypes || selectedValues(document.querySelector("#fuel-types")));
    const items = versionGroupsForModels(versions, modelCodes);
    select.innerHTML = versionGroupMarkup(items);
    select.disabled = items.length === 0;
    if (field) field.hidden = items.length === 0;
    setSelectedVersionCodes(select, selectedVersions || []);
  }

  function populateControls(catalog) {
    document.querySelector("#models").innerHTML = optionMarkup(catalog.facets.models, "code", modelOptionLabel);
    populateVersions(catalog, [], []);
    document.querySelector("#transmissions").innerHTML = '<option value="">Dowolna</option>'
      + optionMarkup(catalog.facets.transmissions, "code", (item) => item.name);
    document.querySelector("#fuel-types").innerHTML = '<option value="">Dowolne paliwo</option>'
      + optionMarkup(catalog.facets.fuel_types || [], "code", (item) => item.name);
    populatePowertrains(catalog, []);
    document.querySelector("#seats").innerHTML = seatOptionMarkup(catalog.facets.seat_counts.map(String));
    document.querySelector("#required-equipment").innerHTML = optionMarkup(
      catalog.facets.equipment, "code", (item) => `${item.name} (${item.code})`
    );
  }

  function criteriaFromControls() {
    const transmission = document.querySelector("#transmissions").value;
    const search = document.querySelector("#search");
    return {
      models: selectedValues(document.querySelector("#models")),
      versions: selectedVersionCodes(document.querySelector("#versions")),
      transmissions: transmission ? [transmission] : [],
      powertrains: selectedValues(document.querySelector("#powertrains")),
      fuel_types: selectedValues(document.querySelector("#fuel-types")),
      minimum_price_pln: document.querySelector("#minimum-price").value,
      maximum_price_pln: document.querySelector("#maximum-price").value,
      seats: selectedSeatValues(document.querySelector("#seats")),
      seats_mode: document.querySelector("#seats-mode").value,
      required_equipment: selectedValues(document.querySelector("#required-equipment")),
      required_standard_equipment: [],
      search: search ? search.value : ""
    };
  }

  function applyInitialFilters(catalog, filters) {
    const selectedVersions = filters.versions || [];
    const inferredModels = new Set(filters.models || []);
    if (!inferredModels.size && selectedVersions.length) {
      for (const item of catalog.facets.versions) {
        if (selectedVersions.includes(item.code)) inferredModels.add(item.model_code);
      }
    }
    const modelCodes = [...inferredModels];
    setSelected(document.querySelector("#models"), modelCodes);
    populateVersions(catalog, modelCodes, selectedVersions);
    document.querySelector("#transmissions").value = (filters.transmissions || [])[0] || "";
    document.querySelector("#fuel-types").value = (filters.fuel_types || [])[0] || "";
    populateVersions(catalog, modelCodes, selectedVersions, filters.fuel_types || []);
    populatePowertrains(catalog, filters.powertrains || []);
    document.querySelector("#minimum-price").value = filters.minimum_price_pln || "";
    document.querySelector("#maximum-price").value = filters.maximum_price_pln || "";
    setSelectedSeats(document.querySelector("#seats"), Array.isArray(filters.seats) ? filters.seats : (filters.seats ? [filters.seats] : []));
    document.querySelector("#seats-mode").value = filters.seats_mode === "minimum" ? "minimum" : "any";
    setSelected(document.querySelector("#required-equipment"), unique([
      ...(filters.required_equipment || []),
      ...(filters.required_standard_equipment || [])
    ]));
  }

  function initialize() {
    const catalogElement = document.querySelector("#configuration-catalog");
    if (!catalogElement) return;
    const catalog = JSON.parse(catalogElement.textContent);
    populateControls(catalog);
    applyInitialFilters(catalog, catalog.initial_filters || {});
    const results = document.querySelector("#results");
    const equipment = document.querySelector("#required-equipment");

    const update = () => {
      const rawCriteria = criteriaFromControls();
      const facetState = reconcileEquipmentSelection(catalog, rawCriteria);
      const outcome = filterCatalog(catalog, rawCriteria);
      renderSummary(outcome);
      renderResults(results, outcome);
      const detail = { outcome, equipment_availability: facetState };
      results.dkbLastDetail = detail;
      results.dispatchEvent(new CustomEvent("dkb:results-rendered", { detail }));
    };

    const models = document.querySelector("#models");
    const versions = document.querySelector("#versions");
    models.addEventListener("change", () => {
      const selectedVersions = selectedVersionCodes(versions);
      populateVersions(catalog, selectedValues(models), selectedVersions, selectedValues(document.querySelector("#fuel-types")));
      populatePowertrains(catalog, selectedValues(document.querySelector("#powertrains")));
      update();
    });
    const fuelTypes = document.querySelector("#fuel-types");
    fuelTypes.addEventListener("change", () => {
      const selectedVersions = selectedVersionCodes(versions);
      populateVersions(catalog, selectedValues(models), selectedVersions, selectedValues(fuelTypes));
      populatePowertrains(catalog, selectedValues(document.querySelector("#powertrains")));
      update();
    });
    versions.addEventListener("change", () => {
      populatePowertrains(catalog, selectedValues(document.querySelector("#powertrains")));
      update();
    });
    for (const element of document.querySelectorAll("#filters input, #filters select")) {
      if (element === models || element === fuelTypes || element === versions) continue;
      element.addEventListener(element.tagName === "SELECT" ? "change" : "input", update);
    }
    document.querySelector("#reset").addEventListener("click", () => {
      const filters = document.querySelector("#filters");
      HTMLFormElement.prototype.reset.call(filters);
      for (const element of document.querySelectorAll("#filters select[multiple]")) setSelected(element, []);
      setSelectedSeats(document.querySelector("#seats"), []);
      populateVersions(catalog, [], [], []);
      populatePowertrains(catalog, []);
      update();
    });
    update();
  }

  if (typeof document !== "undefined") {
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", initialize);
    else initialize();
  }

  return {
    normalizeCriteria,
    effectiveFuelTypeCode,
    matchesFuelTypes,
    selectedSeatValues,
    setSelectedSeats,
    seatOptionMarkup,
    modelThumbnailMarkup,
    evaluate,
    filterCatalog,
    sortConfigurations,
    modelOptionLabel,
    versionOptionLabel,
    versionsForModels,
    powertrainsForSelection,
    versionGroupsForModels,
    selectedVersionCodes,
    equipmentAvailable,
    availableEquipmentCodes,
    differentiatingEquipmentCodes,
    equipmentCoverage,
    reconcileEquipmentSelection,
    criteriaWithoutEquipment
  };
});

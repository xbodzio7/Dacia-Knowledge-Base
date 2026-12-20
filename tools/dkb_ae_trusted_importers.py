"""Single source of truth for DKB AE trusted importer adapters."""
from __future__ import annotations

# importer_type -> (fixed importer script, fixed master CSV)
IMPORTER_REGISTRY: dict[str, tuple[str, str]] = {
    "configuration_values": ("tools/import_configuration_values.py", "data/master/configuration_attribute_values.csv"),
    "configuration_value_ranges": ("tools/import_configuration_value_ranges.py", "data/master/configuration_attribute_value_ranges.csv"),
    "configuration_prices": ("tools/import_configuration_prices.py", "data/master/configuration_prices.csv"),
    "configuration_attribute_availability": ("tools/import_configuration_attribute_availability.py", "data/master/configuration_attribute_availability.csv"),
}

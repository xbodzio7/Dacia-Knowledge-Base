"""Single source of truth for DKB AE trusted importer adapters.

Only repository-maintained importer types, scripts and master targets belong here.
Manifests may select a type; they may never supply a command or target path.
"""
from __future__ import annotations

# importer_type -> (fixed importer script, fixed master CSV)
IMPORTER_REGISTRY: dict[str, tuple[str, str]] = {
    "configuration_values": (
        "tools/import_configuration_values.py",
        "data/master/configuration_attribute_values.csv",
    ),
    "configuration_value_ranges": (
        "tools/import_configuration_value_ranges.py",
        "data/master/configuration_attribute_value_ranges.csv",
    ),
    "configuration_prices": (
        "tools/import_configuration_prices.py",
        "data/master/configuration_prices.csv",
    ),
    "configuration_attribute_availability": (
        "tools/import_configuration_attribute_availability.py",
        "data/master/configuration_attribute_availability.csv",
    ),
}


def master_path_for(importer_type: str) -> str:
    """Return the fixed master target for a registered importer type."""
    try:
        return IMPORTER_REGISTRY[importer_type][1]
    except KeyError as exc:
        raise ValueError(f"unregistered trusted importer type: {importer_type!r}") from exc

"""Configuration lifecycle helpers for source-dated historical evidence."""
from __future__ import annotations

import re
from collections.abc import Mapping


_RETIREMENT_DATE = re.compile(r"\beffective\s+(\d{4}-\d{2}-\d{2})", re.IGNORECASE)


def is_available_on_source_date(
    configuration: Mapping[str, str],
    source_document_date: str,
) -> bool:
    """Return whether a configuration existed in the catalogue on a source date.

    Current active configurations are always eligible. A currently inactive
    configuration remains valid for older source evidence only when its
    recorded retirement/effective date is later than the source document date.
    Unknown lifecycle dates fail closed.
    """
    if configuration.get("status") == "active":
        return True
    if configuration.get("status") != "inactive" or not source_document_date:
        return False
    match = _RETIREMENT_DATE.search(configuration.get("notes", ""))
    return bool(match and source_document_date < match.group(1))

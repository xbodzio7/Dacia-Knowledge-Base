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

    Current active configurations are eligible unless their notes identify a
    later introduction date. A currently inactive configuration remains valid
    for older source evidence only when its recorded retirement/effective date
    is later than the source document date. Unknown inactive lifecycle dates
    fail closed.
    """
    if not source_document_date:
        return False
    notes = configuration.get("notes", "")
    match = _RETIREMENT_DATE.search(notes)
    status = configuration.get("status")
    if status == "active":
        if match and ("current" in notes.casefold() or "introduced" in notes.casefold()):
            return source_document_date >= match.group(1)
        return True
    if status == "inactive":
        return bool(match and source_document_date < match.group(1))
    return False

"""Read-only legacy attribute aliases and canonical write protection."""

from __future__ import annotations

import csv
from pathlib import Path

REGISTRY_PATH = Path("data/master/attribute_aliases.csv")
FIELDS = ("alias_code", "canonical_code", "status", "rationale")


def load_attribute_aliases(root: Path) -> tuple[dict[str, str], list[str]]:
    """Load aliases and validate that each points to a distinct active attribute."""

    root = root.resolve()
    path = root / REGISTRY_PATH
    if not path.is_file():
        return {}, [f"{REGISTRY_PATH.as_posix()}: file not found"]
    try:
        with path.open(encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            if tuple(reader.fieldnames or ()) != FIELDS:
                return {}, [
                    f"{REGISTRY_PATH.as_posix()}: expected header {FIELDS}, "
                    f"found {tuple(reader.fieldnames or ())}"
                ]
            rows = [
                {key: (value or "").strip() for key, value in row.items()}
                for row in reader
                if any((value or "").strip() for value in row.values())
            ]
        with (root / "data/master/attributes.csv").open(
            encoding="utf-8-sig", newline=""
        ) as handle:
            attributes = {
                row.get("code", ""): row
                for row in csv.DictReader(handle)
            }
    except (OSError, csv.Error, UnicodeDecodeError) as exc:
        return {}, [f"{REGISTRY_PATH.as_posix()}: cannot read alias contract: {exc}"]

    aliases: dict[str, str] = {}
    errors: list[str] = []
    for row_number, row in enumerate(rows, start=2):
        alias = row.get("alias_code", "")
        canonical = row.get("canonical_code", "")
        if not alias or not canonical:
            errors.append(f"{REGISTRY_PATH.as_posix()}: row {row_number}: empty alias/canonical code")
            continue
        if alias == canonical:
            errors.append(f"{REGISTRY_PATH.as_posix()}: row {row_number}: alias points to itself")
            continue
        if alias in aliases:
            errors.append(f"{REGISTRY_PATH.as_posix()}: row {row_number}: duplicate alias '{alias}'")
            continue
        if row.get("status") != "read_legacy_only":
            errors.append(
                f"{REGISTRY_PATH.as_posix()}: row {row_number}: status must be read_legacy_only"
            )
        if alias not in attributes:
            errors.append(f"{REGISTRY_PATH.as_posix()}: row {row_number}: unknown alias '{alias}'")
        elif attributes[alias].get("status") != "active":
            errors.append(f"{REGISTRY_PATH.as_posix()}: row {row_number}: alias '{alias}' is not active")
        if canonical not in attributes:
            errors.append(f"{REGISTRY_PATH.as_posix()}: row {row_number}: unknown canonical '{canonical}'")
        elif attributes[canonical].get("status") != "active":
            errors.append(
                f"{REGISTRY_PATH.as_posix()}: row {row_number}: canonical '{canonical}' is not active"
            )
        aliases[alias] = canonical

    for alias, canonical in aliases.items():
        if canonical in aliases:
            errors.append(
                f"{REGISTRY_PATH.as_posix()}: alias chain is not allowed: "
                f"'{alias}' points to alias '{canonical}'"
            )
    return aliases, errors


def reject_legacy_attribute_write(root: Path, attribute_code: str) -> None:
    """Reject new imports under a registered legacy alias."""

    aliases, errors = load_attribute_aliases(root)
    if errors:
        raise ValueError("attribute-alias registry is invalid: " + "; ".join(errors))
    canonical = aliases.get(attribute_code)
    if canonical:
        raise ValueError(
            f"attribute {attribute_code!r} is a read-only legacy alias; "
            f"use canonical attribute {canonical!r} for new observations"
        )

#!/usr/bin/env python3
"""Block redundant PDF page analysis when the canonical candidate ledger proves prior extraction."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any


class ReuseGuardError(RuntimeError):
    """Raised when the existing evidence ledger cannot safely establish reuse."""


def inspect_reuse(
    ledger: dict[str, Any],
    source_sha256: str,
    start_page: int,
    end_page: int,
    refresh_reason: str = "",
) -> dict[str, Any]:
    digest = source_sha256.lower()
    if not re.fullmatch(r"[0-9a-f]{64}", digest):
        raise ReuseGuardError("source SHA-256 must contain exactly 64 hexadecimal characters")
    if start_page < 1 or end_page < start_page or end_page - start_page + 1 > 25:
        raise ReuseGuardError("page range must be ordered, 1-based and no longer than 25 pages")

    sources = ledger.get("sources")
    candidates = ledger.get("candidates")
    if not isinstance(sources, list) or not isinstance(candidates, list):
        raise ReuseGuardError("candidate ledger must contain sources and candidates arrays")

    matching_sources = [source for source in sources if source.get("source_sha256", "").lower() == digest]
    if len(matching_sources) > 1:
        raise ReuseGuardError("candidate ledger contains duplicate source SHA-256 registrations")

    if not matching_sources:
        return {
            "decision": "allow",
            "reason": "source SHA-256 is not present in the canonical candidate ledger",
            "source_sha256": digest,
            "requested_pages": list(range(start_page, end_page + 1)),
            "previously_extracted_pages": [],
            "overlap_pages": [],
            "refresh_reason": refresh_reason.strip() or None,
        }

    source = matching_sources[0]
    declared_pages = source.get("declared_pages")
    if not isinstance(declared_pages, int) or declared_pages < 1 or end_page > declared_pages:
        raise ReuseGuardError("requested page range is outside the registered source page count")
    source_code = source.get("source_code")
    if not isinstance(source_code, str) or not source_code:
        raise ReuseGuardError("matching source entry has no stable source_code")

    previously_extracted_pages = sorted({
        item.get("page")
        for item in candidates
        if item.get("source_sha256", "").lower() == digest
        and item.get("source_code") == source_code
        and isinstance(item.get("page"), int)
    })
    requested = list(range(start_page, end_page + 1))
    overlap = sorted(set(requested).intersection(previously_extracted_pages))
    if not overlap:
        decision = "allow"
        reason = "none of the requested pages has candidate evidence in the canonical ledger"
    elif len(refresh_reason.strip()) >= 20:
        decision = "allow_with_documented_refresh"
        reason = "overlapping pages already have candidate evidence; explicit refresh reason supplied"
    else:
        decision = "block"
        reason = (
            "requested pages already have extracted candidate evidence; reuse the existing ledger "
            "or provide a specific refresh reason of at least 20 characters"
        )

    return {
        "decision": decision,
        "reason": reason,
        "source_code": source_code,
        "source_sha256": digest,
        "requested_pages": requested,
        "previously_extracted_pages": previously_extracted_pages,
        "overlap_pages": overlap,
        "refresh_reason": refresh_reason.strip() or None,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ledger", required=True, type=Path)
    parser.add_argument("--source-sha256", required=True)
    parser.add_argument("--start-page", required=True, type=int)
    parser.add_argument("--end-page", required=True, type=int)
    parser.add_argument("--refresh-reason", default="")
    args = parser.parse_args()
    try:
        ledger = json.loads(args.ledger.read_text(encoding="utf-8"))
        result = inspect_reuse(
            ledger,
            args.source_sha256,
            args.start_page,
            args.end_page,
            args.refresh_reason,
        )
    except (OSError, json.JSONDecodeError, ReuseGuardError) as exc:
        print(f"PDF reuse guard could not establish a safe decision: {exc}", file=sys.stderr)
        return 2

    print(json.dumps(result, ensure_ascii=False, indent=2))
    if result["decision"] == "block":
        print("::error::PDF extraction blocked to prevent repeating existing source-page work.")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

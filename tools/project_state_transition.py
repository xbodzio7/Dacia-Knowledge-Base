#!/usr/bin/env python3
"""Validate legal package-state transitions and source-backed next-package selection."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
from datetime import date
from pathlib import Path, PurePosixPath
from typing import Any, Mapping, Sequence

SHA_RE = re.compile(r"^[0-9a-f]{40}$")
STATUS_TRANSITIONS = {
    "planned": {"planned", "active", "blocked", "complete"},
    "active": {"active", "blocked", "complete"},
    "blocked": {"blocked", "active", "complete"},
    "complete": {"complete"},
}
IDENTITY_FIELDS = (
    "package_id",
    "kind",
    "name",
    "goal",
    "source_paths",
    "report_id",
    "report_path",
)


class TransitionError(RuntimeError):
    """Raised when a proposed canonical package-state transition is unsafe."""


def _git(repository: Path, *arguments: str) -> str:
    result = subprocess.run(
        ["git", *arguments],
        cwd=repository,
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if result.returncode != 0:
        detail = (result.stderr or result.stdout).strip()
        raise TransitionError(f"git {' '.join(arguments)} failed: {detail}")
    return result.stdout.strip()


def _package(state: Mapping[str, Any], key: str) -> Mapping[str, Any]:
    value = state.get(key)
    if not isinstance(value, dict):
        raise TransitionError(f"state.{key} must be an object")
    for field in ("package_id", "kind", "name", "status", "goal"):
        item = value.get(field)
        if not isinstance(item, str) or not item.strip():
            raise TransitionError(f"state.{key}.{field} must be a non-empty string")
    if value["status"] not in STATUS_TRANSITIONS:
        raise TransitionError(f"state.{key}.status is invalid: {value['status']!r}")
    return value


def _safe_repository_file(repository: Path, value: Any, label: str) -> Path:
    if not isinstance(value, str) or not value.strip():
        raise TransitionError(f"{label} must be a non-empty repository-relative path")
    relative = PurePosixPath(value)
    if relative.is_absolute() or ".." in relative.parts or "\\" in value:
        raise TransitionError(f"{label} is not a safe repository-relative path: {value!r}")
    root = repository.resolve()
    path = (root / Path(*relative.parts)).resolve()
    if not path.is_relative_to(root):
        raise TransitionError(f"{label} resolves outside the repository: {value!r}")
    if not path.is_file():
        raise TransitionError(f"{label} does not exist in the candidate tree: {value}")
    return path


def _changed_paths(repository: Path, base_ref: str, head_ref: str) -> set[str]:
    output = _git(repository, "diff", "--name-only", f"{base_ref}...{head_ref}")
    return {
        line.strip().replace("\\\\", "/")
        for line in output.splitlines()
        if line.strip()
    }


def _report_declares_completion(repository: Path, report_path: str) -> bool:
    path = _safe_repository_file(repository, report_path, "next_package.report_path")
    try:
        report = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise TransitionError(f"cannot read package completion report {report_path}: {exc}") from exc
    if not isinstance(report, dict):
        return False
    source = report.get("source")
    source = source if isinstance(source, dict) else {}
    statuses = {
        report.get("status"),
        report.get("coverage_state"),
        source.get("coverage_state"),
    }
    completed_statuses = {
        "complete",
        "completed",
        "fully_assimilated",
        "fully_assimilated_with_deferrals",
        "fully_reconciled",
    }
    return bool(statuses & completed_statuses)


def _commit_changed_paths(repository: Path, commit_sha: str) -> set[str]:
    output = _git(
        repository,
        "diff-tree",
        "--no-commit-id",
        "--name-only",
        "-r",
        commit_sha,
    )
    return {
        line.strip().replace("\\\\", "/")
        for line in output.splitlines()
        if line.strip()
    }


def _find_squash_merge_commit(
    repository: Path,
    pull_request: int,
    report_path: str,
    head_ref: str,
) -> str | None:
    """Resolve a historical PR package receipt to its reachable squash merge."""
    candidates = _git(
        repository,
        "log",
        "--format=%H",
        "--fixed-strings",
        f"--grep=#{pull_request}",
        head_ref,
    )
    matches: list[str] = []
    for candidate in candidates.splitlines():
        message = _git(repository, "show", "-s", "--format=%B", candidate)
        if (
            f"(#{pull_request})" not in message
            and f"Merge pull request #{pull_request}" not in message
        ):
            continue
        if report_path in _commit_changed_paths(repository, candidate):
            matches.append(candidate)
    if len(matches) > 1:
        raise TransitionError(
            f"multiple reachable squash/merge commits for PR #{pull_request} "
            f"contain {report_path}: {matches}"
        )
    return matches[0] if matches else None


def _validate_completion(
    package: Mapping[str, Any],
    repository: Path,
    head_ref: str,
    *,
    changed_paths: set[str],
    pull_request_number: int | None,
) -> None:
    completion = package.get("completion")
    if not isinstance(completion, dict):
        raise TransitionError(
            "a package newly marked complete requires current_package.completion evidence"
        )
    pull_request = completion.get("pull_request")
    if not isinstance(pull_request, int) or isinstance(pull_request, bool) or pull_request < 1:
        raise TransitionError("completion.pull_request must be a positive integer")
    package_sha = completion.get("package_commit_sha")
    merge_sha = completion.get("merge_commit_sha")
    if package_sha is not None and (
        not isinstance(package_sha, str) or SHA_RE.fullmatch(package_sha) is None
    ):
        raise TransitionError(
            "completion.package_commit_sha must be a lowercase 40-character SHA"
        )
    if merge_sha is not None and (
        not isinstance(merge_sha, str) or SHA_RE.fullmatch(merge_sha) is None
    ):
        raise TransitionError(
            "completion.merge_commit_sha must be a lowercase 40-character SHA"
        )
    if package_sha is None and merge_sha is None:
        raise TransitionError(
            "completion requires a package_commit_sha or merge_commit_sha"
        )
    if pull_request_number is not None and pull_request != pull_request_number:
        raise TransitionError(
            f"completion.pull_request must match the current PR #{pull_request_number}"
        )
    completed_on = completion.get("completed_on")
    if not isinstance(completed_on, str):
        raise TransitionError("completion.completed_on must be an ISO date")
    try:
        date.fromisoformat(completed_on)
    except ValueError as exc:
        raise TransitionError("completion.completed_on must be an ISO date") from exc

    report_path = completion.get("report_path")
    if (
        package_sha is None
        and report_path in changed_paths
        and pull_request_number is not None
    ):
        raise TransitionError(
            "a delivery PR that changes the completed report must use "
            "completion.package_commit_sha, not a post-merge merge_commit_sha"
        )
    _safe_repository_file(repository, report_path, "completion.report_path")
    package_report = package.get("report_path")
    if package_report and package_report != report_path:
        raise TransitionError(
            "completion.report_path must match current_package.report_path"
        )

    merge_evidence_sha = merge_sha
    if merge_evidence_sha is None and package_sha is not None and pull_request_number is None:
        merge_evidence_sha = _find_squash_merge_commit(
            repository,
            pull_request,
            report_path,
            head_ref,
        )

    evidence_sha = merge_evidence_sha or package_sha
    if package_sha is not None:
        if pull_request_number is not None and report_path not in changed_paths:
            raise TransitionError(
                "a newly completed package PR must change the exact current_package.report_path"
            )
        package_paths = _git(
            repository,
            "diff-tree",
            "--no-commit-id",
            "--name-only",
            "-r",
            package_sha,
        )
        if report_path not in {
            line.strip().replace("\\\\", "/")
            for line in package_paths.splitlines()
            if line.strip()
        }:
            raise TransitionError(
                "completion.package_commit_sha must identify a commit that changed "
                "the declared report"
            )
    if merge_evidence_sha is not None:
        message = _git(repository, "show", "-s", "--format=%B", merge_evidence_sha)
        if f"#{pull_request}" not in message:
            raise TransitionError(
                "completion merge commit message does not reference "
                f"the recorded PR #{pull_request}"
            )
        if report_path not in _commit_changed_paths(repository, merge_evidence_sha):
            raise TransitionError(
                "completion.merge_commit_sha or its discovered squash merge must contain "
                "the declared report"
            )
    ancestor = subprocess.run(
        ["git", "merge-base", "--is-ancestor", evidence_sha, head_ref],
        cwd=repository,
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if ancestor.returncode != 0:
        raise TransitionError(
            f"completion evidence commit {evidence_sha} is not an ancestor of candidate {head_ref}"
        )


def _validate_next_sources(package: Mapping[str, Any], repository: Path) -> None:
    paths = package.get("source_paths")
    source_kind = str(package.get("kind", "")).startswith("source_")
    if paths is None:
        if source_kind:
            raise TransitionError(
                "source-kind next_package must declare non-empty source_paths"
            )
        return
    if not isinstance(paths, list) or not paths:
        raise TransitionError("next_package.source_paths must be a non-empty list")
    if any(not isinstance(value, str) or not value.strip() for value in paths):
        raise TransitionError("next_package.source_paths must contain non-empty strings")
    if len(paths) != len(set(paths)):
        raise TransitionError("next_package.source_paths must not contain duplicates")
    for index, value in enumerate(paths):
        _safe_repository_file(
            repository,
            value,
            f"next_package.source_paths[{index}]",
        )


def _model_tokens(value: Any) -> set[str]:
    """Extract conservative model/body-style tokens from report metadata.

    Sandero hatchback and Sandero Stepway are separate source/configuration
    families. Prefer the longer Stepway token so a Stepway report cannot create
    a false generic-Sandero overlap.
    """
    tokens: set[str] = set()
    model_names = {"bigster", "duster", "jogger", "sandero", "sandero-stepway", "spring", "striker"}

    def add_text(text: str) -> None:
        normalized = text.lower().replace("_", "-")
        if "sandero-stepway" in normalized:
            tokens.add("sandero-stepway")
            normalized = normalized.replace("sandero-stepway", "")
        tokens.update(
            name for name in model_names - {"sandero-stepway", "sandero"}
            if name in normalized
        )
        if "sandero" in normalized:
            tokens.add("sandero")

    if isinstance(value, dict):
        for key, item in value.items():
            if key in {"model_code", "model", "model_family"} and isinstance(item, str):
                add_text(item)
            elif key == "configurations" and isinstance(item, list):
                for config in item:
                    if isinstance(config, str):
                        add_text(config)
            else:
                tokens.update(_model_tokens(item))
    elif isinstance(value, list):
        for item in value:
            tokens.update(_model_tokens(item))
    return tokens


def _package_model_tokens(package: Mapping[str, Any]) -> set[str]:
    tokens: set[str] = set()
    for path in package.get("source_paths", []) if isinstance(package.get("source_paths"), list) else []:
        stem = Path(path).stem.lower().replace("-", "_").replace(" ", "_")
        if "sandero_stepway" in stem:
            tokens.add("sandero-stepway")
            stem = stem.replace("sandero_stepway", "")
        tokens.update(
            name for name in {"bigster", "duster", "jogger", "sandero", "spring", "striker"}
            if name in stem
        )
    return tokens


def _validate_scope_overlap(
    package: Mapping[str, Any],
    repository: Path,
    registered: Mapping[str, Mapping[str, Any]],
    reviewed_report_ids: Sequence[str],
    evidence: Mapping[str, Any],
) -> None:
    """Require an explicit, machine-checkable resolution for same-model prior reports."""
    package_models = _package_model_tokens(package)
    resolutions = evidence.get("scope_resolutions")
    if not isinstance(resolutions, list):
        resolutions = []
    by_report: dict[str, Mapping[str, Any]] = {
        item.get("report_id"): item
        for item in resolutions
        if isinstance(item, dict) and isinstance(item.get("report_id"), str)
    }
    for report_id in reviewed_report_ids:
        entry = registered[report_id]
        report_path = entry.get("json_path")
        report_file = _safe_repository_file(
            repository, report_path, f"selection_evidence.scope_report[{report_id}]"
        )
        try:
            report = json.loads(report_file.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise TransitionError(f"cannot read reviewed report {report_id}: {exc}") from exc
        overlap = package_models & _model_tokens(report)
        if not overlap:
            continue
        resolution = by_report.get(report_id)
        if not isinstance(resolution, Mapping):
            raise TransitionError(
                f"source-package scope overlaps reviewed report {report_id} "
                f"for model(s) {', '.join(sorted(overlap))}; add selection_evidence.scope_resolutions"
            )
        for field in ("overlap_basis", "excluded_scope", "residual_scope"):
            value = resolution.get(field)
            if not isinstance(value, str) or len(value.strip()) < 20:
                raise TransitionError(
                    f"scope_resolutions[{report_id}].{field} must explain the overlap in at least 20 characters"
                )
        if not any(model in resolution["overlap_basis"].lower() for model in overlap):
            raise TransitionError(
                f"scope_resolutions[{report_id}].overlap_basis must name overlapping model(s): "
                + ", ".join(sorted(overlap))
            )


def _validate_registry_state_consistency(
    state: Mapping[str, Any], repository: Path
) -> None:
    """Ensure canonical completion receipts and report registry describe the same history."""
    registry_path = _safe_repository_file(
        repository, "data/reporting/report_registry.json", "report_registry"
    )
    try:
        registry = json.loads(registry_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise TransitionError(f"cannot read report registry: {exc}") from exc
    entries = registry.get("reports") if isinstance(registry, dict) else None
    if not isinstance(entries, list):
        raise TransitionError("report_registry.reports must be a list")
    by_path = {
        item.get("json_path"): item
        for item in entries
        if isinstance(item, dict) and isinstance(item.get("json_path"), str)
    }
    current = state.get("current_package")
    if not isinstance(current, dict):
        raise TransitionError("state.current_package must be an object")
    completion = current.get("completion")
    is_complete = current.get("status") == "complete"
    if is_complete:
        if not isinstance(completion, dict):
            raise TransitionError("completed current_package has no durable completion receipt")
        report_path = completion.get("report_path")
    else:
        report_path = current.get("report_path")
    report_id = current.get("report_id")
    if isinstance(report_path, str) and report_path:
        entry = by_path.get(report_path)
        if is_complete and not isinstance(entry, dict):
            raise TransitionError(
                "completed current_package report_path is absent from report_registry; "
                "state and completion history are inconsistent"
            )
        if isinstance(entry, dict):
            if isinstance(report_id, str) and entry.get("report_id") != report_id:
                raise TransitionError(
                    "current_package report_id does not match report_registry entry"
                )
            report_file = _safe_repository_file(
                repository, report_path, "current_package.report_path"
            )
            try:
                report = json.loads(report_file.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError) as exc:
                raise TransitionError(f"cannot read current package report: {exc}") from exc
            declares_completion = _report_declares_completion(repository, report_path)
            if is_complete and not declares_completion:
                raise TransitionError(
                    "current_package is marked complete but its registered report does not declare completion"
                )
            if not is_complete and declares_completion:
                raise TransitionError(
                    "current_package is not complete but its registered report declares completion; "
                    "state and completion history are inconsistent"
                )
            metadata = report.get("report_metadata", {}) if isinstance(report, dict) else {}
            if isinstance(metadata, dict):
                registered_id = metadata.get("report_id")
                if isinstance(report_id, str) and registered_id and registered_id != report_id:
                    raise TransitionError(
                        "current package report metadata report_id does not match canonical state"
                    )
    elif is_complete:
        raise TransitionError("completed current_package has no report_path")

    # A completion receipt must never be published while its package is still
    # queued as next_package. The report and registry may be introduced in one
    # PR only when the same state transition promotes that package to a
    # completed current_package with its PR-bound completion evidence.
    next_package = state.get("next_package")
    if isinstance(next_package, dict):
        next_report_path = next_package.get("report_path")
        if isinstance(next_report_path, str) and next_report_path:
            next_entry = by_path.get(next_report_path)
            if isinstance(next_entry, dict):
                next_report_id = next_package.get("report_id")
                if (
                    isinstance(next_report_id, str)
                    and next_entry.get("report_id") != next_report_id
                ):
                    raise TransitionError(
                        "next_package report_id does not match report_registry entry"
                    )
                next_report_file = _safe_repository_file(
                    repository, next_report_path, "next_package.report_path"
                )
                try:
                    next_report = json.loads(
                        next_report_file.read_text(encoding="utf-8")
                    )
                except (OSError, json.JSONDecodeError) as exc:
                    raise TransitionError(
                        f"cannot read next package report {next_report_path}: {exc}"
                    ) from exc
                if _report_declares_completion(repository, next_report_path):
                    raise TransitionError(
                        "next_package report is registered as completed before package "
                        "closeout; promote it to current_package=complete and record "
                        "completion evidence in the same PR"
                    )
                next_metadata = (
                    next_report.get("report_metadata", {})
                    if isinstance(next_report, dict)
                    else {}
                )
                if isinstance(next_metadata, dict):
                    registered_id = next_metadata.get("report_id")
                    if (
                        isinstance(next_report_id, str)
                        and registered_id
                        and registered_id != next_report_id
                    ):
                        raise TransitionError(
                            "next package report metadata report_id does not match canonical state"
                        )


def _validate_next_package_selection(package: Mapping[str, Any], repository: Path) -> None:
    """Require durable evidence that a newly selected source package was gap-checked."""
    if not str(package.get("kind", "")).startswith("source_"):
        return
    evidence = package.get("selection_evidence")
    if not isinstance(evidence, dict):
        raise TransitionError(
            "a newly selected source package requires selection_evidence with "
            "reviewed_report_ids, reviewed_evidence_paths and residual_scope"
        )
    report_ids = evidence.get("reviewed_report_ids")
    if (
        not isinstance(report_ids, list)
        or not report_ids
        or any(not isinstance(value, str) or not value.strip() for value in report_ids)
        or len(report_ids) != len(set(report_ids))
    ):
        raise TransitionError(
            "selection_evidence.reviewed_report_ids must be a non-empty unique list"
        )
    evidence_paths = evidence.get("reviewed_evidence_paths")
    if (
        not isinstance(evidence_paths, list)
        or not evidence_paths
        or any(not isinstance(value, str) or not value.strip() for value in evidence_paths)
        or len(evidence_paths) != len(set(evidence_paths))
    ):
        raise TransitionError(
            "selection_evidence.reviewed_evidence_paths must be a non-empty unique list"
        )
    residual_scope = evidence.get("residual_scope")
    if not isinstance(residual_scope, str) or not residual_scope.strip():
        raise TransitionError("selection_evidence.residual_scope must be non-empty")

    registry_path = _safe_repository_file(
        repository,
        "data/reporting/report_registry.json",
        "report_registry",
    )
    try:
        registry = json.loads(registry_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise TransitionError(f"cannot read report registry: {exc}") from exc
    entries = registry.get("reports") if isinstance(registry, dict) else None
    if not isinstance(entries, list):
        raise TransitionError("report_registry.reports must be a list")
    registered = {
        item.get("report_id"): item
        for item in entries
        if isinstance(item, dict) and isinstance(item.get("report_id"), str)
    }
    registered_ids = set(registered)
    missing_ids = sorted(set(report_ids) - registered_ids)
    if missing_ids:
        raise TransitionError(
            "selection_evidence references unregistered report IDs: "
            + ", ".join(missing_ids)
        )
    for report_id in report_ids:
        report_path = registered[report_id].get("json_path")
        _safe_repository_file(
            repository,
            report_path,
            f"selection_evidence.report_json_paths[{report_id}]",
        )
    candidate_report_id = package.get("report_id")
    if isinstance(candidate_report_id, str) and candidate_report_id in registered_ids:
        raise TransitionError(
            "next_package.report_id is already registered; select a genuinely new "
            "package report or explicitly replan the existing package"
        )
    for index, value in enumerate(evidence_paths):
        _safe_repository_file(
            repository,
            value,
            f"selection_evidence.reviewed_evidence_paths[{index}]",
        )
    _validate_scope_overlap(package, repository, registered, report_ids, evidence)


def _require_replanning(
    state: Mapping[str, Any],
    expected_from: str,
    expected_to: str,
) -> None:
    replan = state.get("package_replanning")
    if not isinstance(replan, dict):
        raise TransitionError(
            "current package skips previous next_package; add an explicit package_replanning record"
        )
    if (
        replan.get("from_package_id") != expected_from
        or replan.get("to_package_id") != expected_to
    ):
        raise TransitionError(
            "package_replanning from_package_id/to_package_id do not match the actual transition"
        )
    for field in ("reason", "decision_ref"):
        value = replan.get(field)
        if not isinstance(value, str) or not value.strip():
            raise TransitionError(f"package_replanning.{field} must be non-empty")


def validate_transition(
    previous: Mapping[str, Any],
    current: Mapping[str, Any],
    repository: Path,
    *,
    head_ref: str = "HEAD",
    base_ref: str | None = None,
    pull_request_number: int | None = None,
) -> None:
    """Validate one state change against the exact base state and candidate tree."""
    changed_paths = (
        _changed_paths(repository, base_ref, head_ref) if base_ref is not None else set()
    )
    old_current = _package(previous, "current_package")
    old_next = _package(previous, "next_package")
    new_current = _package(current, "current_package")
    new_next = _package(current, "next_package")

    old_id = old_current["package_id"]
    new_id = new_current["package_id"]
    old_status = old_current["status"]
    new_status = new_current["status"]

    if old_id == new_id:
        if new_status not in STATUS_TRANSITIONS[old_status]:
            raise TransitionError(
                f"illegal current_package status transition: {old_status} -> {new_status}"
            )
    else:
        if old_status != "complete":
            raise TransitionError(
                "cannot replace current_package while the previous current package is not complete"
            )
        if new_id != old_next["package_id"]:
            _require_replanning(current, str(old_next["package_id"]), str(new_id))
        selection = current.get("next_package_selection")
        rationale = current.get("rationale")
        if not isinstance(selection, str) or not selection.strip():
            raise TransitionError("package promotion requires next_package_selection")
        if not isinstance(rationale, str) or not rationale.strip():
            raise TransitionError("package promotion requires a non-empty rationale")

    old_current_report = old_current.get("report_path")
    if (
        old_id == new_id
        and new_status != "complete"
        and isinstance(old_current_report, str)
        and old_current_report in changed_paths
        and _report_declares_completion(repository, old_current_report)
    ):
        raise TransitionError(
            "the current_package report declares completion, but current_package.status "
            "is not complete in the same PR"
        )

    old_next_report = old_next.get("report_path")
    if (
        isinstance(old_next_report, str)
        and old_next_report in changed_paths
        and _report_declares_completion(repository, old_next_report)
        and (new_id != old_next["package_id"] or new_status != "complete")
    ):
        raise TransitionError(
            "the current next_package report declares completion, but project/state.json "
            "does not promote that package to current_package=complete in the same PR"
        )

    if new_status == "complete":
        if old_id != new_id or old_status != "complete":
            completion = new_current.get("completion")
            # A package may have been delivered and merged before a later
            # documentation-only PR promotes the already-merged next_package.
            # In that case, validate its original merge receipt from repository
            # history rather than requiring the historical delivery PR number
            # to equal the current lifecycle-closeout PR number.
            historical_promotion = (
                new_id == old_next["package_id"]
                and isinstance(completion, Mapping)
                and isinstance(completion.get("merge_commit_sha"), str)
            )
            _validate_completion(
                new_current,
                repository,
                head_ref,
                changed_paths=changed_paths,
                pull_request_number=(
                    None if historical_promotion else pull_request_number
                ),
            )
        elif new_current.get("completion") is not None:
            historical_report = new_current["completion"].get("report_path")
            _validate_completion(
                new_current,
                repository,
                head_ref,
                # Historical merge-commit receipts are validated against the
                # repository history, not treated as files changed by this PR.
                changed_paths=set(),
                pull_request_number=None,
            )
    elif new_current.get("completion") is not None:
        raise TransitionError("current_package.completion is allowed only for a complete package")

    identity_changed = any(
        old_next.get(field) != new_next.get(field)
        for field in IDENTITY_FIELDS
    )
    if identity_changed and old_id == new_id:
        selection = current.get("next_package_selection")
        rationale = current.get("rationale")
        if (
            not isinstance(selection, str)
            or not selection.strip()
            or selection == previous.get("next_package_selection")
        ):
            raise TransitionError(
                "changing next_package identity/scope requires a new next_package_selection"
            )
        if (
            not isinstance(rationale, str)
            or not rationale.strip()
            or rationale == previous.get("rationale")
        ):
            raise TransitionError(
                "changing next_package identity/scope requires a new rationale"
            )
    _validate_registry_state_consistency(current, repository)
    _validate_next_package_selection(new_next, repository)
    _validate_next_sources(new_next, repository)


def self_test() -> int:
    """Exercise lifecycle evidence and distinct Dacia model/body-style tokens."""
    if _model_tokens({"model_code": "sandero_iii"}) != {"sandero"}:
        raise TransitionError("Sandero hatchback model token self-test failed")
    if _model_tokens({"model_code": "sandero_stepway_iii"}) != {"sandero-stepway"}:
        raise TransitionError("Sandero Stepway model token self-test failed")
    if _package_model_tokens({"source_paths": ["PDF/Broszury/DACIA SANDERO broszura 20260202.pdf"]}) != {"sandero"}:
        raise TransitionError("Sandero hatchback source-path token self-test failed")
    if _package_model_tokens({"source_paths": ["PDF/Broszury/DACIA SANDERO STEPWAY broszura 20260202.pdf"]}) != {"sandero-stepway"}:
        raise TransitionError("Sandero Stepway source-path token self-test failed")
    with tempfile.TemporaryDirectory(prefix="dkb-state-transition-") as temporary:
        repository = Path(temporary)
        _git(repository, "init", "-b", "main")
        _git(repository, "config", "user.name", "DKB lifecycle self-test")
        _git(repository, "config", "user.email", "dkb-self-test@example.invalid")
        report = repository / "reports" / "package.json"
        current_report = repository / "reports" / "current-package.json"
        source_file = repository / "sources" / "source.pdf"
        registry_file = repository / "data" / "reporting" / "report_registry.json"
        report.parent.mkdir(parents=True)
        source_file.parent.mkdir(parents=True)
        registry_file.parent.mkdir(parents=True)
        source_file.write_bytes(b"test source")
        registry_file.write_text(
            json.dumps({"reports": [{"report_id": "prior-report", "json_path": "reports/package.json"}]}) + "\n",
            encoding="utf-8",
        )
        report.write_text(json.dumps({"status": "in_progress"}) + "\n", encoding="utf-8")
        current_report.write_text(
            json.dumps({"status": "in_progress"}) + "\n",
            encoding="utf-8",
        )
        _git(repository, "add", ".")
        _git(repository, "commit", "-m", "test: create package report")
        base_ref = _git(repository, "rev-parse", "HEAD")

        report.write_text(
            json.dumps({"status": "fully_assimilated_with_deferrals"}) + chr(10),
            encoding="utf-8",
        )
        _git(repository, "add", ".")
        _git(repository, "commit", "-m", "test: complete package report")
        package_sha = _git(repository, "rev-parse", "HEAD")
        current_report.write_text(
            json.dumps({"status": "fully_reconciled"}) + chr(10),
            encoding="utf-8",
        )
        _git(repository, "add", ".")
        _git(repository, "commit", "-m", "test: complete current package report")

        previous = {
            "current_package": {
                "package_id": "previous",
                "kind": "review",
                "name": "Previous",
                "status": "active",
                "goal": "Previous package",
            },
            "next_package": {
                "package_id": "candidate",
                "kind": "review",
                "name": "Candidate",
                "status": "active",
                "goal": "Candidate package",
                "report_path": "reports/package.json",
            },
        }
        try:
            validate_transition(
                previous,
                previous,
                repository,
                head_ref="HEAD",
                base_ref=base_ref,
                pull_request_number=123,
            )
        except TransitionError as exc:
            if "does not promote" not in str(exc):
                raise
        else:
            raise TransitionError("completed next-package report was not required to close")

        # A report may already be complete and registered in the base tree.
        # It must still be rejected while canonical state leaves its package
        # queued as next_package (even when the report itself is unchanged in
        # the candidate PR).
        try:
            _validate_registry_state_consistency(previous, repository)
        except TransitionError as exc:
            if "next_package report is registered as completed" not in str(exc):
                raise
        else:
            raise TransitionError(
                "completed next-package report registry receipt was accepted before closeout"
            )

        promoted = {
            "current_package": {
                **previous["next_package"],
                "status": "complete",
                "completion": {
                    "pull_request": 123,
                    "package_commit_sha": package_sha,
                    "completed_on": "2026-11-25",
                    "report_path": "reports/package.json",
                },
            },
            "next_package": {
                "package_id": "following",
                "kind": "review",
                "name": "Following",
                "status": "planned",
                "goal": "Following package",
            },
            "next_package_selection": "Following package",
            "rationale": "Selected from the verified repository backlog.",
        }
        # The candidate report belongs to the current package being completed.
        # Start this closeout case with that package already active; the separate
        # case above covers promotion from a completed prior package.
        promotion_previous = {
            "current_package": {
                **previous["next_package"],
                "status": "active",
                "report_path": "reports/package.json",
            },
            "next_package": {
                "package_id": "following",
                "kind": "review",
                "name": "Following",
                "status": "planned",
                "goal": "Following package",
            },
        }
        validate_transition(
            promotion_previous,
            promoted,
            repository,
            head_ref="HEAD",
            base_ref=base_ref,
            pull_request_number=123,
        )
        try:
            validate_transition(
                promotion_previous,
                promoted,
                repository,
                head_ref="HEAD",
                base_ref=base_ref,
                pull_request_number=124,
            )
        except TransitionError as exc:
            if "must match the current PR" not in str(exc):
                raise
        else:
            raise TransitionError("completion evidence accepted the wrong PR number")

        # A PR-bound package_commit_sha remains valid historical evidence
        # in later PRs; the report must not be re-edited to preserve its receipt.
        validate_transition(
            promoted,
            promoted,
            repository,
            head_ref="HEAD",
            base_ref=base_ref,
            pull_request_number=124,
        )

        # After the PR-bound closeout has been validated, model the durable
        # post-merge receipt separately. A merge-commit receipt is historical
        # evidence and must not require the report to change in this later PR.
        report.write_text(
            json.dumps(
                {
                    "status": "fully_assimilated_with_deferrals",
                    "post_merge_receipt": True,
                }
            )
            + "\n",
            encoding="utf-8",
        )
        _git(repository, "add", "reports/package.json")
        _git(repository, "commit", "-m", "Merge pull request #123")
        merge_sha = _git(repository, "rev-parse", "HEAD")

        # A later lifecycle PR may promote a package whose delivery PR was
        # already squash-merged while canonical state still listed it as next.
        historical_previous = {
            "current_package": {
                "package_id": "previous",
                "kind": "review",
                "name": "Previous",
                "status": "complete",
                "goal": "Previous package",
            },
            "next_package": {**previous["next_package"], "status": "active"},
        }
        historical_promotion = {
            "current_package": {
                **promoted["current_package"],
                "completion": {
                    "pull_request": 123,
                    "merge_commit_sha": merge_sha,
                    "completed_on": "2026-11-25",
                    "report_path": "reports/package.json",
                },
            },
            "next_package": promoted["next_package"],
            "next_package_selection": "Candidate package",
            "rationale": "The original delivery PR was already merged; this PR closes the delayed lifecycle pointer.",
        }
        validate_transition(
            historical_previous,
            historical_promotion,
            repository,
            head_ref="HEAD",
            base_ref=base_ref,
            pull_request_number=124,
        )

        # Resolve the GitHub squash merge from its PR number when the
        # durable state still contains only the original package commit SHA.
        validate_transition(
            promoted,
            promoted,
            repository,
            head_ref="HEAD",
            base_ref=base_ref,
            pull_request_number=124,
        )
        promoted["current_package"]["completion"]["merge_commit_sha"] = merge_sha
        validate_transition(
            promoted,
            promoted,
            repository,
            head_ref="HEAD",
            base_ref=base_ref,
            pull_request_number=124,
        )

        source_candidate = {
            "current_package": promoted["current_package"],
            "next_package": {
                "package_id": "source-candidate",
                "kind": "source_cennik_reconciliation",
                "name": "Source Candidate",
                "status": "planned",
                "goal": "Review a source-backed residual gap.",
                "source_paths": ["sources/source.pdf"],
                "report_id": "new-source-report",
                "report_path": "reports/new-source-report.json",
            },
            "next_package_selection": "Source Candidate",
            "rationale": "Selected after reviewing the source-linked report history.",
        }
        try:
            validate_transition(
                promoted,
                source_candidate,
                repository,
                head_ref="HEAD",
                base_ref=base_ref,
                pull_request_number=123,
            )
        except TransitionError as exc:
            if "selection_evidence" not in str(exc):
                raise
        else:
            raise TransitionError("source-package selection without evidence was accepted")

        source_candidate["next_package"]["selection_evidence"] = {
            "reviewed_report_ids": ["prior-report"],
            "reviewed_evidence_paths": ["reports/package.json"],
            "residual_scope": "A distinct, uncompleted residual source scope.",
        }
        validate_transition(
            promoted,
            source_candidate,
            repository,
            head_ref="HEAD",
            base_ref=base_ref,
            pull_request_number=123,
        )

        spring_source = repository / "sources" / "spring-brochure.pdf"
        spring_source.write_bytes(b"spring brochure")
        spring_report = repository / "reports" / "spring-prior.json"
        spring_report.write_text(
            json.dumps({"registration": {"model_code": "spring"}, "status": "in_progress"}) + "\n",
            encoding="utf-8",
        )
        registry_file.write_text(
            json.dumps({"reports": [
                {"report_id": "prior-report", "json_path": "reports/package.json"},
                {"report_id": "spring-prior", "json_path": "reports/spring-prior.json"}
            ]}) + "\n",
            encoding="utf-8",
        )
        overlap_candidate = json.loads(json.dumps(source_candidate))
        overlap_candidate["next_package"]["source_paths"] = ["sources/spring-brochure.pdf"]
        overlap_candidate["next_package"]["selection_evidence"]["reviewed_report_ids"] = [
            "spring-prior"
        ]
        overlap_candidate["next_package"]["selection_evidence"]["reviewed_evidence_paths"] = [
            "reports/spring-prior.json"
        ]
        try:
            validate_transition(
                promoted, overlap_candidate, repository, head_ref="HEAD",
                base_ref=base_ref, pull_request_number=123,
            )
        except TransitionError as exc:
            if "scope_resolutions" not in str(exc):
                raise
        else:
            raise TransitionError("same-model package overlap without resolution was accepted")
        overlap_candidate["next_package"]["selection_evidence"]["scope_resolutions"] = [{
            "report_id": "spring-prior",
            "overlap_basis": "Spring MY26 model family is shared with the earlier price-list review.",
            "excluded_scope": "The earlier report covered price-list source registration and page-level price matrix review only.",
            "residual_scope": "This package reviews the distinct 22-page brochure narrative, equipment and technical content against existing observations."
        }]
        validate_transition(
            promoted, overlap_candidate, repository, head_ref="HEAD",
            base_ref=base_ref, pull_request_number=123,
        )

        source_selection_without_evidence = json.loads(json.dumps(source_candidate))
        del source_selection_without_evidence["next_package"]["selection_evidence"]
        try:
            validate_transition(
                source_candidate,
                source_selection_without_evidence,
                repository,
                head_ref="HEAD",
                base_ref=base_ref,
                pull_request_number=123,
            )
        except TransitionError as exc:
            if "selection_evidence" not in str(exc):
                raise
        else:
            raise TransitionError("existing source-package selection lost its evidence")

        invalid_report_reference = json.loads(json.dumps(source_candidate))
        invalid_report_reference["next_package"]["selection_evidence"]["reviewed_report_ids"] = [
            "unregistered-report"
        ]
        try:
            validate_transition(
                promoted,
                invalid_report_reference,
                repository,
                head_ref="HEAD",
                base_ref=base_ref,
                pull_request_number=123,
            )
        except TransitionError as exc:
            if "unregistered report IDs" not in str(exc):
                raise
        else:
            raise TransitionError("unregistered selection report ID was accepted")

        missing_evidence_path = json.loads(json.dumps(source_candidate))
        missing_evidence_path["next_package"]["selection_evidence"]["reviewed_evidence_paths"] = [
            "reports/missing-evidence.json"
        ]
        try:
            validate_transition(
                promoted,
                missing_evidence_path,
                repository,
                head_ref="HEAD",
                base_ref=base_ref,
                pull_request_number=123,
            )
        except TransitionError as exc:
            if "does not exist" not in str(exc):
                raise
        else:
            raise TransitionError("missing selection evidence file was accepted")

        duplicate_candidate_report = json.loads(json.dumps(source_candidate))
        duplicate_candidate_report["next_package"]["report_id"] = "prior-report"
        try:
            validate_transition(
                promoted,
                duplicate_candidate_report,
                repository,
                head_ref="HEAD",
                base_ref=base_ref,
                pull_request_number=123,
            )
        except TransitionError as exc:
            if "already registered" not in str(exc):
                raise
        else:
            raise TransitionError("already registered candidate report ID was accepted")

        registry_file.write_text(
            json.dumps({"reports": [
                {"report_id": "prior-report", "json_path": "reports/package.json"},
                {"report_id": "spring-prior", "json_path": "reports/spring-prior.json"},
                {"report_id": "active-report", "json_path": "reports/current-package.json"}
            ]}) + "\n",
            encoding="utf-8",
        )
        current_active = {
            "current_package": {
                "package_id": "active",
                "kind": "review",
                "name": "Active",
                "status": "active",
                "goal": "Active package",
                "report_path": "reports/current-package.json",
            },
            "next_package": {
                "package_id": "following",
                "kind": "review",
                "name": "Following",
                "status": "planned",
                "goal": "Following package",
            },
        }
        try:
            validate_transition(
                current_active,
                current_active,
                repository,
                head_ref="HEAD",
                pull_request_number=123,
            )
        except TransitionError as exc:
            if "state and completion history are inconsistent" not in str(exc):
                raise
        else:
            raise TransitionError("registered completed report with active state was accepted")
    print("PROJECT STATE TRANSITION SELF-TEST: PASS")
    return 0


def _read_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise TransitionError(f"cannot read candidate state {path}: {exc}") from exc
    if not isinstance(value, dict):
        raise TransitionError("candidate project/state.json must contain an object")
    return value


def _read_base_state(repository: Path, base_ref: str) -> dict[str, Any]:
    raw = _git(repository, "show", f"{base_ref}:project/state.json")
    try:
        value = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise TransitionError(f"base state at {base_ref} is invalid JSON: {exc}") from exc
    if not isinstance(value, dict):
        raise TransitionError(f"base state at {base_ref} must contain an object")
    return value


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-ref")
    parser.add_argument("--head-ref", default="HEAD")
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--pull-request-number", type=int)
    parser.add_argument(
        "--repository",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
    )
    args = parser.parse_args(argv)
    if args.self_test:
        return self_test()
    if not args.base_ref:
        parser.error("--base-ref is required unless --self-test is used")
    repository = args.repository.resolve()
    try:
        previous = _read_base_state(repository, args.base_ref)
        current = _read_json(repository / "project" / "state.json")
        validate_transition(
            previous,
            current,
            repository,
            head_ref=args.head_ref,
            base_ref=args.base_ref,
            pull_request_number=args.pull_request_number,
        )
    except (OSError, TransitionError) as exc:
        print(f"PROJECT STATE TRANSITION: FAIL\n{exc}", file=sys.stderr)
        return 1
    print("PROJECT STATE TRANSITION: PASS")
    print(f"Base state: {args.base_ref}")
    print(f"Candidate: {args.head_ref}")
    print(f"Current package: {current['current_package']['name']}")
    print(f"Next package: {current['next_package']['name']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

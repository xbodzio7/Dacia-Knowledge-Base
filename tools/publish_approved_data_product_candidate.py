from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import stat
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path, PurePosixPath
from typing import Any, Callable


CANDIDATE_WORKFLOW = ".github/workflows/data-product-release.yml"
CANDIDATE_ARTIFACT = "versioned-data-product-release-candidate"
MANIFEST_NAME = "data-product-release-manifest.json"
REPOSITORY_ROOT = Path(__file__).resolve().parents[1]


def _gh_json(*arguments: str) -> Any:
    completed = subprocess.run(
        ["gh", "api", *arguments],
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if completed.returncode:
        raise RuntimeError(
            f"GitHub API request failed ({completed.returncode}): "
            f"{completed.stderr.strip()}"
        )
    try:
        return json.loads(completed.stdout)
    except json.JSONDecodeError as exc:
        raise RuntimeError("GitHub API returned invalid JSON.") from exc


def _gh_download_artifact(artifact_id: int, destination: Path) -> None:
    completed = subprocess.run(
        [
            "gh",
            "api",
            f"repos/{os.environ['GITHUB_REPOSITORY']}/actions/artifacts/{artifact_id}/zip",
            "--output",
            str(destination),
        ],
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if completed.returncode:
        raise RuntimeError(
            f"Could not download exact artifact {artifact_id}: "
            f"{completed.stderr.strip()}"
        )


def _collection(payload: Any, key: str) -> list[dict[str, Any]]:
    pages = payload if isinstance(payload, list) else [payload]
    values: list[dict[str, Any]] = []
    for page in pages:
        if isinstance(page, dict):
            items = page.get(key, [])
            if isinstance(items, list):
                values.extend(item for item in items if isinstance(item, dict))
    return values


def eligible_candidate_runs(
    runs: list[dict[str, Any]], source_sha: str
) -> list[dict[str, Any]]:
    eligible = [
        run
        for run in runs
        if run.get("path") == CANDIDATE_WORKFLOW
        and run.get("event") == "workflow_dispatch"
        and run.get("status") == "completed"
        and run.get("conclusion") == "success"
        and run.get("head_branch") == "main"
        and run.get("head_sha") == source_sha
        and isinstance(run.get("id"), int)
    ]
    return sorted(
        eligible,
        key=lambda run: (str(run.get("created_at", "")), int(run["id"])),
        reverse=True,
    )


def select_candidate_artifact(
    artifacts: list[dict[str, Any]],
) -> dict[str, Any] | None:
    matches = [
        artifact
        for artifact in artifacts
        if artifact.get("name") == CANDIDATE_ARTIFACT
        and artifact.get("expired") is False
        and isinstance(artifact.get("id"), int)
    ]
    if len(matches) > 1:
        raise RuntimeError(
            "Candidate run contains multiple unexpired artifacts with the "
            "canonical name; refusing ambiguous selection."
        )
    return matches[0] if matches else None


def validate_archive_entries(archive: zipfile.ZipFile) -> None:
    seen: set[str] = set()
    for info in archive.infolist():
        name = info.filename
        path = PurePosixPath(name)
        mode = (info.external_attr >> 16) & 0o170000
        if (
            not name
            or name in seen
            or path.is_absolute()
            or ".." in path.parts
            or "\\" in name
            or (path.parts and ":" in path.parts[0])
            or mode == stat.S_IFLNK
        ):
            raise RuntimeError(
                f"Candidate artifact contains an unsafe or duplicate ZIP path: {name!r}"
            )
        seen.add(name)


def read_candidate_manifest(archive_path: Path) -> dict[str, Any]:
    try:
        with zipfile.ZipFile(archive_path) as archive:
            validate_archive_entries(archive)
            bad_member = archive.testzip()
            if bad_member is not None:
                raise RuntimeError(
                    f"Candidate artifact ZIP integrity check failed at {bad_member!r}."
                )
            manifest_names = [
                name
                for name in archive.namelist()
                if PurePosixPath(name).name == MANIFEST_NAME
            ]
            if len(manifest_names) != 1:
                raise RuntimeError(
                    "Candidate artifact must contain exactly one release manifest."
                )
            manifest = json.loads(archive.read(manifest_names[0]))
    except (OSError, zipfile.BadZipFile, json.JSONDecodeError) as exc:
        raise RuntimeError("Candidate artifact or release manifest is invalid.") from exc
    if not isinstance(manifest, dict):
        raise RuntimeError("Candidate release manifest must be a JSON object.")
    return manifest


def verify_artifact_digest(archive_path: Path, digest: str) -> None:
    if not isinstance(digest, str) or not re.fullmatch(r"sha256:[0-9a-f]{64}", digest):
        raise RuntimeError("GitHub did not provide a valid SHA-256 artifact digest.")
    actual = hashlib.sha256(archive_path.read_bytes()).hexdigest()
    if actual != digest.removeprefix("sha256:"):
        raise RuntimeError(
            "Downloaded candidate artifact SHA-256 does not match GitHub metadata."
        )


def _extract_archive(archive_path: Path, destination: Path) -> None:
    destination.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(archive_path) as archive:
        validate_archive_entries(archive)
        archive.extractall(destination)


def _verify_release_candidate(
    version: str, source_sha: str, output_directory: Path
) -> None:
    completed = subprocess.run(
        [
            sys.executable,
            str(REPOSITORY_ROOT / "tools" / "data_product_release.py"),
            "--verify",
            "--version",
            version,
            "--commit-sha",
            source_sha,
            "--output-directory",
            str(output_directory),
        ],
        cwd=REPOSITORY_ROOT,
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if completed.returncode:
        raise RuntimeError(
            "Canonical release verification failed for the matching candidate: "
            f"{completed.stdout.strip()} {completed.stderr.strip()}"
        )


def resolve_candidate(
    repository: str,
    version: str,
    source_sha: str,
    output_directory: Path,
    *,
    api_json: Callable[..., Any] = _gh_json,
    download_artifact: Callable[[int, Path], None] = _gh_download_artifact,
    verify_candidate: Callable[[str, str, Path], None] = _verify_release_candidate,
) -> tuple[int, int, str]:
    if not re.fullmatch(r"(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)", version):
        raise RuntimeError("version must use MAJOR.MINOR.PATCH format.")
    if not re.fullmatch(r"[0-9a-f]{40}", source_sha):
        raise RuntimeError("source SHA must be a lowercase 40-character commit SHA.")

    main_ref = api_json(f"repos/{repository}/git/ref/heads/main")
    current_main = main_ref.get("object", {}).get("sha")
    if current_main != source_sha:
        raise RuntimeError(
            "Publisher source SHA is no longer current main: "
            f"expected {source_sha}, current main is {current_main}."
        )

    runs_payload = api_json(
        "--paginate",
        "--slurp",
        f"repos/{repository}/actions/workflows/data-product-release.yml/runs"
        "?branch=main&event=workflow_dispatch&per_page=100",
    )
    runs = eligible_candidate_runs(
        _collection(runs_payload, "workflow_runs"), source_sha
    )
    if not runs:
        raise RuntimeError(
            "No successful candidate-only workflow_dispatch run exists for "
            f"the exact current main SHA {source_sha}."
        )

    output_directory = output_directory.resolve()
    if output_directory.exists() and any(output_directory.iterdir()):
        raise RuntimeError(
            f"Candidate output directory is not empty: {output_directory}"
        )
    output_directory.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(
        prefix="dkb-candidate-discovery-",
        dir=output_directory.parent,
    ) as temporary_directory:
        temporary_root = Path(temporary_directory)
        matching_candidates: list[tuple[int, int, str, Path]] = []

        for run in runs:
            run_id = run["id"]
            artifacts_payload = api_json(
                f"repos/{repository}/actions/runs/{run_id}/artifacts?per_page=100"
            )
            artifact = select_candidate_artifact(
                _collection(artifacts_payload, "artifacts")
            )
            if artifact is None:
                continue

            artifact_id = artifact["id"]
            digest = artifact.get("digest")
            temporary_zip = temporary_root / f"candidate-{run_id}-{artifact_id}.zip"
            download_artifact(artifact_id, temporary_zip)
            verify_artifact_digest(temporary_zip, digest)
            manifest = read_candidate_manifest(temporary_zip)
            if manifest.get("release_version") != version:
                continue
            if manifest.get("repository_commit") != source_sha:
                raise RuntimeError(
                    "Matching-version candidate manifest does not identify "
                    "the exact current main SHA."
                )
            matching_candidates.append(
                (run_id, artifact_id, digest, temporary_zip)
            )

        if not matching_candidates:
            raise RuntimeError(
                "No unexpired, digest-verified candidate artifact matching version "
                f"{version} and exact main SHA {source_sha} was found."
            )

        candidate_digests = {candidate[2] for candidate in matching_candidates}
        if len(candidate_digests) != 1:
            raise RuntimeError(
                "Multiple candidates match this version and main SHA but have "
                "different artifact digests; refusing ambiguous publication."
            )

        selected_run_id, selected_artifact_id, selected_digest, selected_zip = (
            matching_candidates[0]
        )
        _extract_archive(selected_zip, output_directory)
        verify_candidate(version, source_sha, output_directory)
        return selected_run_id, selected_artifact_id, selected_digest

def main() -> int:
    parser = argparse.ArgumentParser(
        description="Find and verify the exact approved DKB release candidate."
    )
    parser.add_argument("--repository", required=True)
    parser.add_argument("--version", required=True)
    parser.add_argument("--source-sha", required=True)
    parser.add_argument("--output-directory", required=True, type=Path)
    args = parser.parse_args()

    if os.environ.get("GITHUB_REF") != "refs/heads/main":
        parser.error("Publisher must be dispatched from main.")
    if os.environ.get("GITHUB_REPOSITORY") != args.repository:
        parser.error("Repository argument does not match the GitHub run context.")
    if os.environ.get("GITHUB_SHA") != args.source_sha:
        parser.error("Source SHA does not match the publisher workflow commit.")
    output_file = os.environ.get("GITHUB_OUTPUT")
    if not output_file:
        parser.error("GITHUB_OUTPUT is unavailable.")

    run_id, artifact_id, digest = resolve_candidate(
        args.repository,
        args.version,
        args.source_sha,
        args.output_directory,
    )
    with Path(output_file).open("a", encoding="utf-8") as stream:
        stream.write(f"candidate_run_id={run_id}\n")
        stream.write(f"artifact_id={artifact_id}\n")
        stream.write(f"artifact_digest={digest}\n")
    print(
        "Verified candidate selection: "
        f"run={run_id}, artifact={artifact_id}, digest={digest}, "
        f"version={args.version}, source_sha={args.source_sha}"
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except RuntimeError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)

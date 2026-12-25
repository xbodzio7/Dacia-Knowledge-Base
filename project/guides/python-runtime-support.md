# Python Runtime Support

Date: 2026-12-24

## Declared package minimum

The package metadata currently declares Python 3.10 or newer (pyproject.toml: requires-python = >=3.10) and Ruff targets Python 3.10. This is the repository's declared compatibility floor, not a recommendation for new deployments.

## Upstream lifecycle

Python 3.10 reached upstream end of support in October 2026. It no longer receives upstream security fixes. DKB must not describe Python 3.10 as a currently supported upstream runtime or recommend it for new installations.

## Current CI and migration constraint

The required repository quality matrix still contains Python 3.10, 3.13 and 3.14. Python 3.10 is therefore currently a legacy compatibility lane. The required status context is part of the repository's protected-main policy; this documentation change does not remove or rename that check and does not change branch protection.

Raising the package minimum to Python 3.13 requires one coordinated change to package metadata, Ruff target, runtime tests, installer/consumer documentation and the required-check policy. The project owner has explicitly required that main branch protection not be changed. Therefore the Python 3.10 required context must not be silently removed or renamed as part of this cleanup. Until the protected-check migration is explicitly resolved, retain the current CI context as a temporary compatibility check while making clear that Python 3.10 is end-of-life.

## Recommended runtimes

- **Python 3.14:** recommended for new environments and the primary complete quality/reporting lane.
- **Python 3.13:** validated lower-bound candidate for the next supported minimum.
- **Python 3.10:** end-of-life legacy CI compatibility only; do not use for new long-lived installations.

## Coordinated retirement checklist

When the owner authorizes the required-check migration, a single PR must update all applicable surfaces together:

1. Set requires-python to >=3.13.
2. Set Ruff target-version to py313.
3. Replace the Python 3.10 matrix lane with Python 3.13 while preserving the 3.14 full-quality lane and Windows validation.
4. Migrate the protected required status context without weakening the six-check merge policy; branch protection must be updated deliberately by the owner, not bypassed by automation.
5. Update installers, package documentation, release metadata and runtime tests.
6. Run the full required quality matrix on the exact PR head and verify published package installation on Python 3.13 and 3.14.

## Immutable historical releases

Existing offline data-product releases are immutable snapshots. A runtime policy change must not rewrite or silently replace previously published release assets.

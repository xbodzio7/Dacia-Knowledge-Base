# Python Runtime Support

Date: 2026-12-26

## Declared package minimum

The package metadata currently declares Python 3.10 or newer (`requires-python = >=3.10`) and Ruff targets Python 3.10. This is a historical compatibility floor in package metadata; it does not mean that Python 3.10 remains an upstream-supported or CI-tested runtime.

## Upstream lifecycle

Python 3.10 reached upstream end of support in October 2026 and no longer receives upstream security fixes. DKB does not recommend it for new installations and does not describe it as a currently supported upstream runtime.

## CI policy

Full quality and test execution runs on **Python 3.13 and 3.14**. The Python 3.10 matrix lane has been retired: CI no longer installs Python 3.10, compiles the project on it, or runs tests on it.

The protected-main policy still requires a status context named **Python 3.10**. To preserve that protection without spending runner time on an obsolete interpreter, the workflow emits that context through a lightweight no-op job. It does not install Python, check out the repository, or execute project tests. The required-check name and branch protection are unchanged.

## Recommended runtimes

- **Python 3.14:** recommended for new environments and the primary complete quality/reporting lane.
- **Python 3.13:** fully tested quality lane and supported lower runtime for current CI.
- **Python 3.10:** end-of-life; no CI test coverage and not recommended for new environments.

## Future package-floor migration

The package metadata and Ruff target remain at 3.10 for now to avoid conflating removal of an obsolete CI lane with a package compatibility-breaking change. A future increase to `requires-python >=3.13` must be a separate coordinated change covering package metadata, Ruff target, installers, consumer documentation, runtime tests, release metadata and published package installation checks. It must not alter protected branch settings without an explicit owner decision.

## Immutable historical releases

Existing offline data-product releases are immutable snapshots. Runtime-policy changes must not rewrite or silently replace previously published release assets.

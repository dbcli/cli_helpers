# CLI Helpers modernization plan

Research snapshot: 2026-12-21. The reference baseline is
[dbcli/mycli#1180](https://github.com/dbcli/mycli/pull/1180), merged
2024-11-25. This inventory covers the follow-up packaging, tooling, dependency,
Python support, and CI modernizations that could apply to CLI Helpers. It
excludes mycli-specific product changes and individual routine dependency or
GitHub Action version bumps.

## Modernization inventory

### Packaging and release metadata

- mycli: [#1183](https://github.com/dbcli/mycli/pull/1183) constrained
  package discovery; [#1299](https://github.com/dbcli/mycli/pull/1299) fixed a
  build deprecation warning; [#1617](https://github.com/dbcli/mycli/pull/1617)
  completed project URLs; [#2063](https://github.com/dbcli/mycli/pull/2063)
  restored Trove classifiers.
- CLI Helpers: PEP 621, setuptools-scm, package discovery, and tag-verified
  publishing were ported in
  [dbcli/cli_helpers#143](https://github.com/dbcli/cli_helpers/pull/143).
  Metadata currently has only a Homepage URL and advertises Unix; revisit
  URLs and platform metadata below.

### Development dependencies and uv

- mycli: [#1246](https://github.com/dbcli/mycli/pull/1246) removed
  `requirements-dev.txt` in favor of pyproject dependencies and uv;
  [#2055](https://github.com/dbcli/mycli/pull/2055) removed duplicate dev
  dependencies; [#2294](https://github.com/dbcli/mycli/pull/2294) ensured tox
  uses the external uv executable.
- CLI Helpers: CI and contributor instructions already use uv, but
  `requirements-dev.txt` remains and tox's default installation is
  tox-managed. mycli does not currently commit `uv.lock`, so a lockfile is not
  assumed to be required.

### Tool configuration

- mycli: [#1741](https://github.com/dbcli/mycli/pull/1741) moved tox and pytest
  config into native pyproject tables; [#1743](https://github.com/dbcli/mycli/pull/1743)
  moved coverage config; [#1790](https://github.com/dbcli/mycli/pull/1790)
  sorted coverage output by missed lines.
- CLI Helpers: pytest and coverage are already configured in pyproject. The
  tox migration is in progress on `j-bennet/tox-pyproject`; coverage sorting
  remains a small follow-up. The Python matrix, no-extras, and packaging
  environments pass through the new config. The docs HTML build passes, while
  `linkcheck` still fails on a Bitbucket 410 and a DNS failure for the old
  Click documentation host.

### Formatting, linting, and imports

- mycli: [#1207](https://github.com/dbcli/mycli/pull/1207) adopted Ruff
  formatting; [#1213](https://github.com/dbcli/mycli/pull/1213) enabled Ruff
  lint checks; [#1224](https://github.com/dbcli/mycli/pull/1224) used Ruff for
  import sorting; [#2353](https://github.com/dbcli/mycli/pull/2353) pinned
  Ruff in tox.
- CLI Helpers uses Black via pre-commit and has no Ruff configuration. Port
  checks incrementally and choose one formatter rather than running Ruff
  format and Black together.

### Python and platform support

- mycli: [#1281](https://github.com/dbcli/mycli/pull/1281) raised the minimum;
  [#2254](https://github.com/dbcli/mycli/pull/2254) and
  [#2269](https://github.com/dbcli/mycli/pull/2269) removed Python 3.10;
  [#2293](https://github.com/dbcli/mycli/pull/2293) added 3.15 CI;
  [#2301](https://github.com/dbcli/mycli/pull/2301) updated classifiers;
  [#2366](https://github.com/dbcli/mycli/pull/2366) made 3.15 the CI default.
- mycli: [#1902](https://github.com/dbcli/mycli/pull/1902) refreshed CI Python
  versions; [#1903](https://github.com/dbcli/mycli/pull/1903) added macOS CI;
  [#1906](https://github.com/dbcli/mycli/pull/1906) added Windows CI;
  [#1959](https://github.com/dbcli/mycli/pull/1959) required platform tests
  before publishing.
- CLI Helpers: the requested 3.11–3.15 range and Linux matrix are in place.
  The full tox matrix passed locally on macOS, but CI currently runs only
  Ubuntu. The user confirmed that Windows and macOS support are desired.

### Dependency hygiene

- mycli: [#1558](https://github.com/dbcli/mycli/pull/1558) tightened
  dependency constraints; [#2052](https://github.com/dbcli/mycli/pull/2052)
  applied `uv audit` recommendations; [#2246](https://github.com/dbcli/mycli/pull/2246)
  added a Dependabot cooldown; [#2443](https://github.com/dbcli/mycli/pull/2443)
  updated tox-related tools for audit results.
- CLI Helpers: audit and update policy are relevant, but mycli's
  application-specific pins are not. Review CLI Helpers' own advisories and
  choose a modest update policy.

### Type checking and CI reuse

- mycli: [#2298](https://github.com/dbcli/mycli/pull/2298) added tox type
  checking; [#2299](https://github.com/dbcli/mycli/pull/2299) gated publishing
  on it; [#2354](https://github.com/dbcli/mycli/pull/2354) shared lint and
  typecheck actions; [#2355](https://github.com/dbcli/mycli/pull/2355) ordered
  publish jobs by their checks. [#2252](https://github.com/dbcli/mycli/pull/2252)
  refined workflow naming and [#2356](https://github.com/dbcli/mycli/pull/2356)
  updated its Ubuntu runner.
- CLI Helpers has no mypy setup. Type checking may benefit the public library
  API, but first measure existing annotation coverage. Shared composite
  actions are only useful if the workflows gain enough duplication.

mycli also made Python 3.15-specific runtime fixes (for example
[#2073](https://github.com/dbcli/mycli/pull/2073) and
[#2295](https://github.com/dbcli/mycli/pull/2295)). CLI Helpers' tests pass on
Python 3.15, so port runtime fixes only if its own tests expose a need. The
mycli WSL jobs and its LLM/dataframe dependency groups are product-specific and
are not assumed to apply here.

## Port plan

1. **Finish the current tox migration.**
   - Complete and merge `j-bennet/tox-pyproject`.
   - Keep tox's native TOML configuration, pytest/coverage settings, and
     documented commands in sync; remove stale `tox.ini` references.
   - Resolve or separately track the existing external-link failures from
     `tox -e docs` linkcheck.
   - Consider `coverage report --sort=Miss` after the migration is merged.

2. **Consolidate development dependencies and uv usage.**
   - Move development tools from `requirements-dev.txt` into a development
     dependency group in `pyproject.toml`; prefer a non-published dev group
     over exposing tooling as a user-facing package extra.
   - Update tox, GitHub Actions, contributor docs, and packaging manifest rules
     to install the group with uv, then remove `requirements-dev.txt`.
   - Keep tox's `uv` executable external to its test environments and verify
     installs work consistently in local and CI environments.

3. **Restore and document cross-platform support.**
   - Add `macos-latest` and `windows-latest` jobs to
     [tests.yml](./.github/workflows/tests.yml). Keep the full 3.11–3.15 matrix
     on Ubuntu; initially test the minimum and maximum supported Python versions
     on macOS and Windows.
   - Run the suite on each platform, fix genuine portability issues, and use
     narrowly scoped test skips only where a behavior is intentionally
     platform-specific. Do not copy mycli's Windows skip list without evidence.
   - Once platform coverage passes, change the `Operating System :: Unix`
     classifier to an accurate cross-platform classifier and document the
     supported operating systems.
   - Require those platform tests to pass before release publication in
     [release.yml](./.github/workflows/release.yml), following the gate pattern
     in mycli's publish workflow. Keep the universal package build itself on
     one platform.

4. **Adopt Ruff deliberately.**
   - Add a pinned Ruff dev dependency and pyproject configuration targeting
     Python 3.11.
   - Compare Ruff formatting with the existing Black style; migrate to one
     formatter and remove the redundant hook.
   - Enable a small lint rule set in CI, then add import sorting if it produces
     useful changes without an unnecessary relative-import rewrite.

5. **Evaluate static typing.**
   - Measure the current annotation/type-check baseline for public modules.
   - If the baseline is practical, add mypy configuration, a tox environment,
     and a CI check. Gate releases on it only after the check is stable.
   - Add `py.typed` only if CLI Helpers intends to advertise inline typing as a
     supported public API.

6. **Improve metadata and dependency maintenance.**
   - Add Documentation, Source, Issues, and Changelog URLs under
     `[project.urls]` in [pyproject.toml](./pyproject.toml).
   - Run `uv audit` against CLI Helpers' own dependency set and address
     actionable findings without copying mycli's application-specific pins.
   - Consider a one-week Dependabot cooldown for dependency updates; do not
     copy routine dependency or GitHub Action version bumps as one-time
     modernization tasks.

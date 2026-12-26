# CLI Helpers modernization plan

Research snapshot: 2026-12-26. The reference baseline is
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
  Project URLs now include Homepage, Documentation, Source, Issues, and
  Changelog.

### Development dependencies and uv

- mycli: [#1246](https://github.com/dbcli/mycli/pull/1246) replaced its
  standalone development requirements file with pyproject dependencies and uv;
  [#2055](https://github.com/dbcli/mycli/pull/2055) removed duplicate dev
  dependencies; [#2294](https://github.com/dbcli/mycli/pull/2294) ensured tox
  uses the external uv executable.
- CLI Helpers: development dependencies are in the non-published `dev`
  dependency group, installed by uv in CI, contributor setup, and tox; this
  replaces the standalone requirements file and tox-managed dependency
  installation.
  mycli does not currently commit `uv.lock`, so a lockfile is not assumed to be
  required.

### Tool configuration

- mycli: [#1741](https://github.com/dbcli/mycli/pull/1741) moved tox and pytest
  config into native pyproject tables; [#1743](https://github.com/dbcli/mycli/pull/1743)
  moved coverage config; [#1790](https://github.com/dbcli/mycli/pull/1790)
  sorted coverage output by missed lines.
- CLI Helpers: pytest, coverage, and tox configuration are in `pyproject.toml`.
  The tox migration was completed in
  [dbcli/cli_helpers#145](https://github.com/dbcli/cli_helpers/pull/145);
  `tox.ini` was removed. The Python matrix, no-extras, and packaging
  environments pass through the native configuration. The docs HTML build
  passes, while `linkcheck` has external failures for a Bitbucket 410 and a DNS
  failure for the old Click documentation host. Sorting coverage output by
  missed lines remains a small follow-up.

### Formatting, linting, and imports

- mycli: [#1207](https://github.com/dbcli/mycli/pull/1207) adopted Ruff
  formatting; [#1213](https://github.com/dbcli/mycli/pull/1213) enabled Ruff
  lint checks; [#1224](https://github.com/dbcli/mycli/pull/1224) used Ruff for
  import sorting; [#2353](https://github.com/dbcli/mycli/pull/2353) pinned
  Ruff in tox.
- CLI Helpers: Ruff is pinned and configured for Python 3.11 with a focused
  lint rule set. Ruff format replaces Black; Ruff lint and formatting checks
  run in CI and pre-commit. Import sorting was enabled in
  [dbcli/cli_helpers#159](https://github.com/dbcli/cli_helpers/pull/159).
  Removed the obsolete Python 2 compatibility branch rather than suppressing
  its undefined-name lint errors.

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
- CLI Helpers: CI tests Python 3.11–3.15 on Linux and the minimum and maximum
  supported versions on macOS and Windows. The README documents those
  platforms, and package classifiers identify Linux, macOS, and Windows.
  Release publication is gated on Linux, macOS, and Windows tests.

### Dependency hygiene

- mycli: [#1558](https://github.com/dbcli/mycli/pull/1558) tightened
  dependency constraints; [#2052](https://github.com/dbcli/mycli/pull/2052)
  applied `uv audit` recommendations; [#2246](https://github.com/dbcli/mycli/pull/2246)
  added a Dependabot cooldown; [#2443](https://github.com/dbcli/mycli/pull/2443)
  updated tox-related tools for audit results.
- CLI Helpers: added Documentation, Source, Issues, and Changelog project
  URLs, and configured Dependabot to check Python project files and GitHub
  Actions daily with a seven-day cooldown for version updates (security
  updates are not delayed). `uv audit --no-dev` found no known vulnerabilities
  in the runtime and optional dependency set. The full audit found two Docutils
  advisories in the development dependency graph on Python 3.11 and 3.12:
  compatible Sphinx 9.0.4 and 9.1.1 require `docutils<0.23`, while the fix is
  in 0.23.1. Sphinx 9.2.0 allows fixed Docutils but requires Python 3.13 or
  newer. Re-audit when Sphinx supports fixed Docutils on Python 3.11 and 3.12;
  do not override the upstream constraint.

### Type checking and CI reuse

- mycli: [#2298](https://github.com/dbcli/mycli/pull/2298) added tox type
  checking; [#2299](https://github.com/dbcli/mycli/pull/2299) gated publishing
  on it; [#2354](https://github.com/dbcli/mycli/pull/2354) shared lint and
  typecheck actions; [#2355](https://github.com/dbcli/mycli/pull/2355) ordered
  publish jobs by their checks. [#2252](https://github.com/dbcli/mycli/pull/2252)
  refined workflow naming and [#2356](https://github.com/dbcli/mycli/pull/2356)
  updated its Ubuntu runner.
- CLI Helpers' public API has 5 of 196 callable parameter/return slots
  annotated (2.6%). A strict baseline using mypy 2.5.0 reports 174 errors
  across 10 of 13 source modules, mostly untyped definitions and calls; it
  also identifies missing third-party stubs and existing type inconsistencies.
  This is not a practical baseline for an immediate CI gate. Shared composite
  actions are only useful if the workflows gain enough duplication.

mycli also made Python 3.15-specific runtime fixes (for example
[#2073](https://github.com/dbcli/mycli/pull/2073) and
[#2295](https://github.com/dbcli/mycli/pull/2295)). CLI Helpers' tests pass on
Python 3.15, so port runtime fixes only if its own tests expose a need. The
mycli WSL jobs and its LLM/dataframe dependency groups are product-specific and
are not assumed to apply here.

## Port plan

1. **Introduce static typing gradually.**
   - Pilot on [utils.py](./cli_helpers/utils.py): fully annotate its public
     functions and the private helpers they depend on, then check the module
     and its tests with mypy. Use the pilot to establish conventions for
     callbacks, iterables, and optional values.
   - Expand by public API area: configuration, output formatting, then
     preprocessors and adapters. Annotate API contracts rather than relying
     only on inferred implementation types.
   - Add mypy to development dependencies and configure tox/CI after the pilot
     demonstrates value. Start by checking annotated modules, then expand
     coverage; use targeted stubs or narrow configuration for untyped
     dependencies instead of blanket ignores.
   - Do not gate releases until the check is stable. Add `py.typed` only after
     CLI Helpers intentionally commits to inline types as a supported public
     API and its exported surface is substantially annotated.

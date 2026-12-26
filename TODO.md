# Open modernization work

Only unfinished work and its plan are listed here.

## Documentation and tooling

### Resolve Sphinx linkcheck failures

The previous docs linkcheck reported a Bitbucket 410 response and a DNS
failure for the old Click documentation host.

Plan:
- Re-run linkcheck.
- Replace unavailable links with maintained sources where possible; otherwise
  add only narrowly scoped ignores for permanently unavailable external URLs.
- Keep the HTML documentation build and linkcheck working.

### Sort coverage output by missed lines

Plan:
- Add `sort = "Miss"` under `[tool.coverage.report]` in `pyproject.toml`.
- Run `coverage report` and verify rows are ordered by missed lines.

## Static typing

The 2026-12-26 baseline found 5 of 196 public callable parameter/return slots
annotated (2.6%). `mypy --strict cli_helpers` reported 174 errors across 10 of
13 source modules, mostly untyped definitions and calls, as well as missing
third-party stubs and existing type inconsistencies.

Plan:
- Pilot on `cli_helpers/utils.py`: annotate its public functions and required
  private helpers, then check the module and its tests with mypy. Use the
  pilot to establish conventions for callbacks, iterables, and optional
  values.
- Expand by public API area: configuration, output formatting, preprocessors,
  and adapters. Annotate API contracts, not only inferred implementation
  types.
- Add mypy to development dependencies and configure tox/CI after the pilot
  demonstrates value. Start with annotated modules and expand coverage; use
  targeted stubs or narrow configuration for untyped dependencies.
- Do not gate releases until the check is stable. Add `py.typed` only if
  CLI Helpers intentionally supports inline types as part of its public API
  and the exported surface is substantially annotated.

## Dependency audit follow-up

The runtime and optional dependency audit found no known vulnerabilities. The
full audit found two Docutils advisories in the development dependency graph
on Python 3.11 and 3.12. Compatible Sphinx 9.0.4 and 9.1.1 require
`docutils<0.23`; fixed Docutils is allowed by Sphinx 9.2.0, which requires
Python 3.13 or newer.

Plan:
- Re-audit when Sphinx supports fixed Docutils on Python 3.11 and 3.12.
- If a compatible release is available, update the dev dependency resolution
  and validate the docs build across the supported Python versions.
- Do not override Sphinx's upstream Docutils constraint.

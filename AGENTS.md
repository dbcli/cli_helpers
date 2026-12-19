# CLI Helpers

CLI Helpers is a Python library for building command-line applications. It provides
configuration helpers and adapters for pretty-printing tabular output.

## Project Structure

```text
/                                      # repository root
├── cli_helpers/                       # library source
│   ├── __init__.py                    # package version
│   ├── compat.py                      # platform compatibility helpers
│   ├── config.py                      # configuration file readers and utilities
│   ├── utils.py                       # shared helpers
│   └── tabular_output/                # table and tabular output adapters
├── tests/                             # pytest test suite
├── docs/                              # Sphinx documentation
├── pyproject.toml                     # PEP 517 build configuration
├── setup.cfg                          # package metadata and pytest settings
├── MANIFEST.in                        # source-distribution file rules
├── tox.ini                            # test environments
├── requirements-dev.txt               # development dependencies
├── tasks.py                           # project setup.py commands
└── CONTRIBUTING.rst                   # contributor setup and workflow
```

## Development

### Python Setup

This project supports Python 3.6 and newer. Use a virtual environment and install
the development dependencies with:

```bash
python -m pip install -r requirements-dev.txt
python -m pip install --editable .
```

Package metadata and dependencies are in `setup.cfg`; build requirements are in
`pyproject.toml`. `MANIFEST.in` explicitly controls additional source-distribution files.

### Testing

Run the focused test suite from the repository root:

```bash
pytest
```

Measure coverage with:

```bash
pytest --cov-report= --cov=cli_helpers
coverage report
```

Run the configured environment matrix with:

```bash
tox
```

When changing packaging behavior, also run:

```bash
check-manifest --ignore .travis/*
python -m build
twine check dist/*
```

Add or update pytest coverage for behavior changes. Keep tests focused and place
shared test helpers in `tests/utils.py` or the appropriate existing test module.

### Python Style

- Format Python files with Black.
- Follow the existing PEP 8 style and import patterns.
- Keep compatibility code inside `cli_helpers/compat.py` rather than duplicating
  platform checks.
- Preserve support for the project's declared Python versions.
- Keep changes small and consistent with nearby APIs.

Format all Python files with:

```bash
black .
```

The pre-commit configuration runs Black.

### Documentation

Build the Sphinx documentation with:

```bash
make -C docs clean html
```

Update `CHANGELOG` for user-visible changes and add new contributor names to
`AUTHORS` when following the repository's contribution workflow.

## Git Workflows

### Git Commit Messages

- Use the present tense.
- Keep the first line under 50 characters.
- Leave the second line blank.
- Wrap all other lines at 72 characters.
- Reference issue or pull request numbers when available.

Never add the AI coding agent as a Git commit author or coauthor. Do not add an
agent attribution, assistant attribution, `Co-authored-by`, or similar trailer
naming the agent to commit messages.

### Pull Requests

Before creating or updating a pull request, inspect and follow
`.github/PULL_REQUEST_TEMPLATE.md` if it exists. Run the relevant tests and report
the exact commands and results.

## See Also

- `CONTRIBUTING.rst`
- `README.rst`
- `setup.cfg`
- `tox.ini`

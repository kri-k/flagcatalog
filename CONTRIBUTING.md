# Contributing

## Local environment

Use Python 3.11 or newer and an isolated virtual environment:

```sh
python -m venv .venv
# Activate the environment for your shell, then:
python -m pip install -e '.[dev]'
```

Run the same checks as CI:

```sh
python -m ruff check .
python -m ruff format --check .
python -m mypy
python -m pytest --cov=flagcatalog --cov-report=term-missing
python -m mkdocs build --strict
python -m build
python -m twine check --strict dist/*
```

The minimum coverage is 95%, including branches. Add tests for observable behavior,
especially enum compatibility and context isolation. Keep runtime dependencies
optional unless a feature cannot reasonably live in an extra.

## Integration checks

After building, run `python scripts/check_wheel.py dist/flagcatalog-0.1.0-py3-none-any.whl`
and `python scripts/check_isolated_hook.py dist/flagcatalog-0.1.0-py3-none-any.whl`.
The latter creates a temporary Git repository and a real isolated pre-commit environment.

Browser checks use `python -m pip install '.[browser]'`,
`python -m playwright install chromium`, and `python -m pytest tests_browser`.

## Documentation

Run `python -m mkdocs serve`. The Material theme includes light/dark modes,
search, copyable examples and generated API reference. Avoid remote fonts and
unnecessary scripts. Check navigation and code samples before proposing changes.

## GitHub setup

Push the repository to GitHub to activate CI. Tests run against CPython 3.11–3.15
on Ubuntu, macOS and Windows. Quality checks build documentation and check the
distribution metadata. CI also installs a wheel into a clean environment outside
the source tree and rebuilds a wheel from the source distribution.

The separate documentation workflow is manual. Enable **Settings → Pages →
Source: GitHub Actions**, then run **Documentation** from the Actions tab.
Set `site_url` in `mkdocs.yml` after the final repository URL is known.

Dependabot proposes weekly updates for Python dependencies and GitHub Actions.
Review changes to enum internals against the full matrix.

## Releases

Follow [the release runbook](docs/releasing.md). Publication uses the manually
triggered Release workflow and PyPI Trusted Publishing after CI succeeds.
Do not commit tokens, credentials, virtual environments or build artifacts.

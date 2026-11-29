<div align="center">

# flagcatalog

**Feature flags, clearly defined.**

A small, typed Python library for feature flag catalogs: readable declarations,
nested groups, safe metadata snapshots, and portable JSON.

![Python 3.11–3.15](https://img.shields.io/badge/python-3.11–3.15-3776AB?logo=python&logoColor=white)
![License MIT](https://img.shields.io/badge/license-MIT-16a085)
![Dependencies zero](https://img.shields.io/badge/core_dependencies-0-16a085)

</div>

```python
from flagcatalog import FlagEnum, block, flag


class Checkout(FlagEnum):
    with block("Payments", task="PAY-123"):
        EXPRESS = flag(descr="Enable express checkout")
        RETRIES = flag(
            schema={"type": "integer", "minimum": 0},
            default_value=3,
        )


assert Checkout.EXPRESS == "express"
assert Checkout.EXPRESS.info.default_value is False
print(Checkout.to_json())
```

## Why use it?

- **One catalog in code.** Keep names, descriptions, tasks, defaults and schemas together.
- **Real string enums.** Pass members to APIs that accept strings; use standard enum lookup.
- **Less repetition.** Nested `block()` declarations share grouping and task metadata.
- **Isolated state.** Context variables isolate concurrent threads and async tasks.
- **Portable output.** Export a versioned JSON catalog for documentation or administration tools.
- **Optional validation.** Check defaults against JSON Schema without adding dependencies to the core.

This package describes flags. Your application or feature management provider decides their runtime values.

## Install

Python 3.11 or newer is required. CI targets CPython 3.11–3.15 on Linux, macOS and Windows.

```sh
python -m pip install flagcatalog
# Optional JSON Schema validation:
python -m pip install 'flagcatalog[validation]'
```

These PyPI commands apply once 0.1.0 is published. Until then, install from a checkout
with `python -m pip install .`. The API is experimental before 1.0.

## Explore

- [Runnable examples and generated JSON/HTML/Markdown catalogs](https://github.com/kri-k/flagcatalog/blob/main/examples/README.md).

- [Getting started](https://github.com/kri-k/flagcatalog/blob/main/docs/getting-started.md) — your first catalog.
- [Declaration guide](https://github.com/kri-k/flagcatalog/blob/main/docs/guide.md) — names, grouping, schemas and exports.
- [Generate catalogs and pre-commit integration](https://github.com/kri-k/flagcatalog/blob/main/docs/generation.md).
- [API reference](https://github.com/kri-k/flagcatalog/blob/main/docs/api.md) — public interfaces.
- [Design and compatibility](https://github.com/kri-k/flagcatalog/blob/main/docs/design.md) — scope and tradeoffs.
- [Contributing](https://github.com/kri-k/flagcatalog/blob/main/CONTRIBUTING.md) — checks, documentation and release preparation.
- [Changelog](https://github.com/kri-k/flagcatalog/blob/main/CHANGELOG.md) — release history.

## Develop

```sh
python -m venv .venv
# Activate .venv using your shell's activation command.
python -m pip install -e '.[dev]'
python -m pytest --cov=flagcatalog --cov-report=term-missing
python -m ruff check .
python -m ruff format --check .
python -m mypy
python -m mkdocs serve
```

Released under the [MIT license](https://github.com/kri-k/flagcatalog/blob/main/LICENSE).

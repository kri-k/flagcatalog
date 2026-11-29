# Runnable examples

Run commands from the repository root after installing the package:

```sh
python -m pip install -e .
python -m examples.regenerate
python -m examples.regenerate --check
```

## Checkout: boolean feature flags

[Definitions](checkout.py) demonstrate automatic and explicit names, descriptions,
boolean defaults, nested groups and task inheritance.

- [HTML catalog](generated/checkout.html) — open directly in a browser.
- [Markdown catalog](generated/checkout.md).
- [JSON catalog](generated/checkout.json) — portable metadata for other tools.

## Search: typed configuration

[Definitions](search.py) demonstrate integer, string, array and object defaults
with JSON Schema, alongside a boolean flag.

- [HTML catalog](generated/search.html) — includes expandable schemas.
- [Markdown catalog](generated/search.md).
- [JSON catalog](generated/search.json) — includes the complete schemas and defaults.

To validate the definitions, install the optional extra and run:

```sh
python -m pip install -e '.[validation]'
python -m flagcatalog examples.search:SearchFlags --validate --output examples/generated/search.json
```

Generated files are committed examples. After changing definitions, regenerate
and review the artifacts. `--check` only checks their freshness; it never writes.
For pre-commit, use `python -m examples.regenerate --check` as a local system hook
with `pass_filenames: false` and `always_run: true`.

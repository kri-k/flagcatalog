# Your first catalog

## Install

Use Python 3.11 or newer. From a checkout of this repository:

```sh
python -m pip install .
```

## Declare the flags

```python
from flagcatalog import FlagEnum, block, flag


class Features(FlagEnum):
    with block("Search", task="SEARCH-42"):
        NEW_RANKER = flag(descr="Use the experimental ranking model")
        PAGE_SIZE = flag(
            schema={"type": "integer", "minimum": 1, "maximum": 100},
            default_value=20,
        )
```

An omitted name becomes the lowercase member name. `NEW_RANKER` therefore has
value `"new_ranker"`. Boolean flags default to `False`.

## Read definitions

```python
assert Features.NEW_RANKER.value == "new_ranker"
assert Features.NEW_RANKER.info.task == "SEARCH-42"
assert Features.PAGE_SIZE.info.default_value == 20
assert Features("new_ranker") is Features.NEW_RANKER
```

`info` returns a detached metadata snapshot. Mutating nested structures in a
snapshot cannot change the registered definition.

## Validate and export

Install the validation extra from the checkout:

```sh
python -m pip install '.[validation]'
```

```python
from pathlib import Path

Features.validate_defaults()
Path("flags.json").write_text(Features.to_json() + "\n", encoding="utf-8")
```

This creates a catalog that can feed your documentation, administration tooling
or a provider adapter. No files are written until your code explicitly writes them.

## Read runtime values separately

Pass the enum member's `.value` and its declared default to your provider's
lookup API. The exact call depends on that provider. A catalog declaration does
not query a service or enable a feature.

# Declaration guide

## Names and string behavior

```python
from enum import auto
from flagcatalog import FlagEnum, block, flag


class Features(FlagEnum):
    FIRST = flag()  # "first"
    SECOND = flag("external-key")  # "external-key"
    THIRD = "third"  # default boolean metadata
    FOURTH = auto()  # "fourth"
```

Names must be nonempty strings. Member identifiers `info`, `get_flag_description`,
`to_dict`, `to_json`, `validate_defaults` and `_flag_descriptions` are reserved
for the catalog API. Duplicate values raise `ValueError`, including
collisions between explicit and automatic names. Standard `_generate_next_value_`
customizations work. A leading underscore, as in `_INTERNAL`, does not exclude an
enum member; use `_ignore_` or `enum.nonmember()` for helper attributes.

`flag(...)` returns a `FlagDef` during class construction. The finished enum
member is a `FlagEnum`, not a `FlagDef`. Reusing a definition generates a fresh
name for each assignment and copies its metadata.

## Nested groups and task inheritance

```python
class Checkout(FlagEnum):
    with block("Payments", task="PAY-123"):
        EXPRESS = flag()
        with block("Receipts"):
            EMAIL = "email_receipts"
        with block(task=""):
            AUDIT = flag()  # inherits the group, clears the task
```

`EMAIL.info.headers` is `("Payments", "Receipts")`; its task is `"PAY-123"`.
A missing task (`None`) inherits; `task=""` explicitly clears it. An empty header
adds no group. `flag(task="OTHER")` overrides the inherited task for one definition.

Contexts are restored even when declaration fails. Threads and asynchronous tasks
have isolated context variables. A newly created async task inherits the context
at creation, following normal `contextvars` behavior. Explicitly copying a context
into another thread carries its grouping intentionally.

A `FlagDef` captures its block when `flag()` is called. A string or `auto()` captures
the block when assigned in the enum body.

## Schemas and defaults

With no schema, the effective schema is `{"type": "boolean"}` and the default must
be a real `bool`. Supplying a schema allows other JSON values:

```python
class Settings(FlagEnum):
    LIMIT = flag(schema={"type": "integer", "minimum": 0}, default_value=10)
```

`schema={}` allows any JSON value. Schema validation is explicit:
`Settings.validate_defaults()` requires the `validation` extra. It checks the
schema and default, raising `ValueError` containing the flag name on failure.
Without `$schema`, the installed `jsonschema` library selects its default draft;
include `$schema` when draft stability matters. Format keywords are annotations;
no `FormatChecker` is enabled. Prefer self-contained schemas; external reference
resolution is delegated to `jsonschema`, not configured by this package.

## Metadata snapshots

`member.info` and `Features.get_flag_description()` return deep copies. The latter
maps string values to `FlagInfo`. The dataclass fields are frozen; nested lists
and dictionaries in the returned snapshot may still be edited locally.

`FlagInfo.effective_schema` resolves the boolean shorthand without changing the
stored `schema` field. Constructor inputs and reusable definitions are also copied
at the registry boundary. Custom values must support `deepcopy`; exports should
use ordinary JSON-compatible data.

## Catalog format

`to_dict()` returns detached Python data. `to_json(indent=2)` serializes it with
Unicode preserved and nonfinite numbers rejected. Passing `indent=None` disables
pretty printing. Repeated exports of an unchanged catalog preserve declaration
order and produce the same result.

```json
{
  "format_version": 1,
  "flags": [
    {
      "name": "express",
      "description": "One-click checkout",
      "task": "PAY-123",
      "headers": ["Checkout"],
      "schema": {"type": "boolean"},
      "default_value": false
    }
  ]
}
```

Consumers should check `format_version`. Changing this structure incompatibly
requires a new format version. JSON export does not itself validate defaults
against schemas; call `validate_defaults()` when that check is required.

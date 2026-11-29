# Design & compatibility

## Scope

The package is a source-controlled catalog of feature flag definitions. It has
no required runtime dependencies and does not implement remote storage,
percentage rollouts, user targeting or runtime flag evaluation.

Use it when several tools need the same names and metadata. If you only need
arbitrary properties on an enum, consider
[enum-properties](https://enum-properties.readthedocs.io/en/stable/).

## Python support

The supported target is CPython 3.11–3.15. `requires-python = ">=3.11"` permits
newer interpreters, but a new minor release is supported only after its CI matrix
passes. Linux, macOS and Windows are included in the matrix. PyPy and free-threaded
builds are not currently claimed as tested targets.

The adapter subclasses `EnumDict` on Python 3.13+ and `_EnumDict` on 3.11–3.12. It
also relies on enum namespace bookkeeping, isolated in `_enum.py`. This is a
compatibility maintenance cost and the reason every supported minor version
needs tests. Public callers should use only exports from `flagcatalog`.

Static types and `py.typed` are shipped. Type checkers do not execute the custom
metaclass: some tools may display the declaration expression's type (`FlagDef`)
for a member, even though its runtime type is the enum. No custom checker plugin
is provided. Avoid relying on inferred `FlagDef` methods on finished members.

## Migration from the prototype

Import public interfaces directly from `flagcatalog`.

- Replace direct use of `FlagFactory.HEADERS` and `TASKS` with `block()`.
- Empty task strings now clear inheritance; omit the argument to inherit.
- Duplicate names raise an error rather than overwriting metadata.
- Registry access returns copies. Modifying a returned mapping no longer changes definitions.
- Nonboolean defaults need an explicit schema.

## Stability

Version 0.1.0 is an initial, experimental API. Breaking changes before 1.0 will be
called out in the changelog. Schema validation is opt-in; explicitly pin the
validation dependency in your application if its draft behavior must remain fixed.

## Supported enum declarations

Members support strings, `auto()`, `flag(...)`, and `enum.member(flag(...))`.
Properties, methods, `_ignore_`, and `enum.nonmember()` follow enum rules.
Direct `FlagDef` construction enforces the same name/schema/default checks as
`flag()`. Built-in aliases are deliberately rejected.

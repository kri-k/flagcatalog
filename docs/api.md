# API reference

Import public interfaces from `flagcatalog`. Modules beginning with `_` are internal.

::: flagcatalog.flag

::: flagcatalog.block

::: flagcatalog.FlagEnum
    options:
      members:
        - info
        - get_flag_description
        - to_dict
        - to_json
        - validate_defaults

::: flagcatalog.FlagInfo

::: flagcatalog.FlagDef

## FlagName

`FlagName` is a type alias for `str`; exported registry keys use the actual flag
value, which may differ from its Python enum member name.

## Document renderers

`flagcatalog.cli.render_html` and `flagcatalog.cli.render_markdown` are public
rendering functions returning strings without writing files. Their signatures are
part of the experimental API; private helpers are not.

::: flagcatalog.cli.render_html

::: flagcatalog.cli.render_markdown

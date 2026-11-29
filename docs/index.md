<div class="hero" markdown>
<span class="eyebrow">PYTHON · DECLARATIVE CATALOGS · ZERO CORE DEPENDENCIES</span>

# Feature flags,<br>clearly defined.

Give every flag a name, a purpose, and a place.<br>
Keep the catalog beside your code. Take the metadata anywhere.

[Get started](getting-started.md){ .md-button .md-button--primary }
[Explore the API](api.md){ .md-button }
</div>

```python
from flagcatalog import FlagEnum, block, flag


class Features(FlagEnum):
    with block("Checkout", task="PAY-123"):
        EXPRESS = flag(descr="One-click checkout")
        RECEIPTS = flag("email_receipts", default_value=True)
```

<div class="grid cards" markdown>

- **Declare once**

    Names, defaults, descriptions and schemas live together in ordinary Python.

- **Organize naturally**

    Nested blocks capture groups and task references without repeating metadata.

- **Export anywhere**

    A versioned JSON catalog gives documentation and admin tools a common input.

- **Stay lightweight**

    The core uses the standard library. JSON Schema validation is an optional extra.

</div>

## From declaration to catalog

```python
assert Features.EXPRESS == "express"
assert Features.EXPRESS.info.headers == ("Checkout",)
print(Features.to_json())
```

!!! info "Definitions, with a clear boundary"
    `flagcatalog` stores declarations. Runtime evaluation, rollout rules and remote
    storage belong to your application or provider. `bool(Features.EXPRESS)` is
    string truthiness, **not** the flag's current state.

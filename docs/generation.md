# Generate catalog documentation

Generate a portable JSON catalog, a Markdown document or a standalone HTML page from an importable
`FlagEnum` class. HTML includes groups, descriptions, task references, defaults
and expandable schemas. Blocks form a collapsible tree, expanded by default,
with recursive flag counts. Groups appear at their first declaration and sibling
entries retain declaration order. Reopened blocks with the same full path merge;
identically named blocks under different parents stay separate. Ungrouped flags
appear at the root. It works offline, adapts to light/dark mode and escapes
all metadata. Output is deterministic: no timestamps or machine-specific paths.

```sh
python -m flagcatalog myapp.flags:Features --output docs/flags.json
python -m flagcatalog myapp.flags:Features --format html --output docs/flags.html --title "Product flags"
```

The installed `flagcatalog` command accepts the same arguments. Run from your
repository root. For a `src` layout, install your application into the environment
running the command. The module is imported normally, so its dependencies must
be installed and its import-time code will execute. Prefer a lightweight module
containing only definitions.

Use `--validate` with the `validation` extra to check schemas and defaults first.
The output directory is created as needed. Files are UTF-8 with LF newlines. Generation writes a temporary file beside the
destination and atomically replaces the output after a successful write.

## Markdown

```sh
python -m flagcatalog myapp.flags:Features --format markdown --output docs/flags.md --title "Product flags"
```

Markdown includes a nested outline, links to individual flags, group headings,
descriptions, tasks, defaults and JSON Schema code blocks. It supports `--check`
and `--validate` exactly like the other formats. Explicit HTML anchors keep links
stable across reordering; Markdown viewers must allow those anchors for navigation
to work. Metadata is escaped so it cannot inject formatting or HTML. Groups deeper
than heading level six retain their full hierarchy in the outline.

## Quick navigation

A collapsible **Flag structure** outline appears above the full catalog. Its
nested groups mirror the blocks; each flag links to its complete description.
Anchors are derived from the flag value and remain stable when declarations are
reordered or regrouped. Renaming a flag changes its anchor.

A small inline script expands the target card's ancestor groups, scrolls to it
and moves keyboard focus there. This also works when opening a direct fragment
URL, and when clicking the same link again after collapsing a group. There are
no external assets or network requests. Without JavaScript, the ordinary anchors
still work with expanded groups; collapsed ancestors must be opened manually.

## Check in pre-commit

Add this to your `.pre-commit-config.yaml` when using an existing project environment:

```yaml
repos:
  - repo: local
    hooks:
      - id: flagcatalog-docs
        name: Check flag documentation
        language: system
        entry: python -m flagcatalog
        args: [myapp.flags:Features, --format, html, --output, docs/flags.html, --check]
        pass_filenames: false
        always_run: true
```

Install this package and your project dependencies in that environment, then run
`pre-commit install`. The hook runs on every commit, including changes to modules
imported indirectly by the catalog. It does not change or stage files.

`--check` returns **0** when the file is current, **1** when missing or outdated,
and **2** for import, validation or generation errors. To update a stale document,
run the same command without `--check`, review the result and stage it yourself.
Remove `--check` from the hook if you prefer regeneration during commits.

The repository also ships a `flagcatalog-docs` hook manifest for use through a
Git repository URL once published. Its isolated Python environment requires your
application dependencies in `additional_dependencies`; source-root modules are
importable from the working directory. Do not use a guessed release URL or tag.

## CI

Run the same command with `--check` in CI after installing your application.
Commit generated files so that the check can compare them byte for byte.

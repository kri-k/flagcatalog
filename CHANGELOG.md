# Changelog

## 0.1.0 — Unreleased

- Establish `flagcatalog` as the distribution, import and CLI name.
- Add JSON, HTML and Markdown generation, navigation trees and pre-commit checks.
- Preserve Markdown paragraphs and write artifacts atomically.
- Validate directly constructed definitions and support forced enum members.

- Package the prototype as `flagcatalog` using a `src` layout and PEP 561 typing.
- Capture metadata for string and automatic enum members at assignment time.
- Preserve standard enum handling of properties, methods and ignored attributes.
- Reject duplicate and empty flag names.
- Isolate declaration blocks with context variables.
- Return detached metadata snapshots and support direct member metadata access.
- Export versioned JSON catalogs and optionally validate JSON Schema defaults.
- Add documentation, cross-platform Python 3.11–3.15 CI and distribution checks.

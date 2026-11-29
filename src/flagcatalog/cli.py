"""Deterministic catalog generation for humans and Git hooks."""

from __future__ import annotations

import argparse
import importlib
import json
import os
import sys
import tempfile
from dataclasses import dataclass, field
from html import escape
from pathlib import Path
from typing import Any

from . import FlagEnum

_STYLE = """
:root{color-scheme:light dark;font-family:system-ui,sans-serif;
background:light-dark(#f4f7f8,#101c22);color:light-dark(#172f39,#e0eef1)}
body{max-width:960px;margin:auto;padding:48px 24px}h1{font-size:clamp(2rem,5vw,3.5rem);
letter-spacing:-.045em;margin:12px 0}header{margin-bottom:40px}
.eyebrow{color:light-dark(#087e82,#79dad4);text-transform:uppercase;letter-spacing:.16em;
font-size:.75rem;font-weight:700}.card{background:light-dark(white,#192b34);
border:1px solid light-dark(#dae5e8,#304a56);border-radius:16px;padding:24px;margin:18px 0}
h2{margin:8px 0;overflow-wrap:anywhere}p{line-height:1.65;white-space:pre-wrap}
.meta{color:light-dark(#45636e,#abc5ce);font-size:.85rem}pre{overflow:auto;padding:16px;
border-radius:8px;background:light-dark(#eef4f5,#0e1e26)}summary{cursor:pointer}
.group{margin:24px 0}.group>summary{font-size:1.15rem;font-weight:700;
overflow-wrap:anywhere;padding:12px 0}.count{font-size:.8rem;font-weight:400;opacity:.7;
margin-left:12px}.branch{border-left:2px solid light-dark(#c7dedf,#365861);
padding-left:20px;margin-left:6px}summary:focus-visible{outline:2px solid #087e82;
outline-offset:4px}@media(max-width:600px){body{padding:24px 12px}.branch{padding-left:10px}
.card{padding:16px}}
.toc{padding:20px 24px;border:1px solid light-dark(#c7dedf,#365861);
border-radius:16px;margin-bottom:32px}.toc>summary{font-weight:700}.toc ul{list-style:none;
padding-left:20px}.toc li{margin:10px 0;overflow-wrap:anywhere}
a{color:light-dark(#087e82,#79dad4)}.card{scroll-margin-top:24px}
.card:target{outline:3px solid light-dark(#087e82,#79dad4)}
code{font-size:.9rem}footer{margin-top:40px;font-size:.8rem;opacity:.7}
"""


_NAVIGATION_SCRIPT = """
<script>
(() => {
  function reveal() {
    let id;
    try { id = decodeURIComponent(location.hash.slice(1)); } catch { return; }
    const target = document.getElementById(id);
    if (!target || !target.matches('article.card')) return;
    for (let parent = target.parentElement; parent; parent = parent.parentElement) {
      if (parent.tagName === 'DETAILS') parent.open = true;
    }
    target.scrollIntoView({block: 'start'});
    target.focus({preventScroll: true});
  }
  window.addEventListener('hashchange', reveal);
  document.addEventListener('click', event => {
    const link = event.target.closest('.toc a');
    if (link && link.hash === location.hash) reveal();
  });
  reveal();
})();
</script>
"""


def _anchor(name: str) -> str:
    # UTF-8 hex is collision-free, URL-safe, and stable across catalog reordering.
    return "flag-" + name.encode("utf-8").hex()


def _render_outline(group: _Group) -> str:
    entries = []
    for child in group.children:
        if isinstance(child, _Group):
            entries.append(
                "<li><details open><summary>"
                + escape(child.name)
                + "</summary>"
                + _render_outline(child)
                + "</details></li>"
            )
        else:
            entries.append(
                f'<li><a href="#{_anchor(child["name"])}">{escape(child["name"])}</a></li>'
            )
    return "<ul>" + "".join(entries) + "</ul>"


@dataclass
class _Group:
    name: str = ""
    children: list[_Group | dict[str, Any]] = field(default_factory=list)
    groups: dict[str, _Group] = field(default_factory=dict)
    count: int = 0


def _render_children(group: _Group) -> str:
    parts = []
    for child in group.children:
        if isinstance(child, _Group):
            label = "flag" if child.count == 1 else "flags"
            parts.append(
                '<details class="group" open><summary>'
                f'{escape(child.name)}<span class="count">{child.count} {label}</span>'
                f'</summary><div class="branch">{_render_children(child)}</div></details>'
            )
        else:
            default = escape(json.dumps(child["default_value"], ensure_ascii=False))
            schema = escape(json.dumps(child["schema"], ensure_ascii=False, indent=2))
            parts.append(
                f'<article class="card" id="{_anchor(child["name"])}" tabindex="-1">'
                f"<h2>{escape(child['name'])}</h2>"
                f"<p>{escape(child['description'])}</p>"
                f'<p class="meta">Task: {escape(child["task"]) or "—"}</p>'
                f"<p>Default: <code>{default}</code></p>"
                f"<details><summary>JSON Schema</summary><pre>{schema}</pre></details></article>"
            )
    return "\n".join(parts)


def _catalog_tree(catalog: type[FlagEnum]) -> _Group:
    data = json.loads(catalog.to_json())
    root = _Group()
    for item in data["flags"]:
        node = root
        node.count += 1
        for header in item["headers"]:
            if header not in node.groups:
                child = _Group(name=header)
                node.groups[header] = child
                node.children.append(child)
            node = node.groups[header]
            node.count += 1
        node.children.append(item)
    return root


def render_html(catalog: type[FlagEnum], *, title: str = "Feature flag catalog") -> str:
    """Render an offline tree, merging blocks with identical full header paths."""
    root = _catalog_tree(catalog)
    content = _render_children(root) or "<p>No flags declared.</p>"
    outline = (
        '<nav aria-label="Flag structure"><details class="toc" open>'
        "<summary>Flag structure</summary>" + _render_outline(root) + "</details></nav>"
        if root.count
        else ""
    )
    return (
        '<!doctype html>\n<html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        f"<title>{escape(title)}</title><style>{_STYLE}</style></head><body>"
        f'<header><div class="eyebrow">flagcatalog · catalog</div><h1>{escape(title)}</h1>'
        f"<p>{root.count} flags · Definitions and declared defaults</p></header>"
        f"{outline}<main>{content}</main><footer>Generated by flagcatalog. "
        "These definitions do not represent runtime flag states.</footer>"
        f"{_NAVIGATION_SCRIPT}</body></html>\n"
    )


def _markdown_text(value: str) -> str:
    # Encode punctuation so metadata cannot introduce Markdown or raw HTML.
    return "".join(
        character if character.isalnum() or character == " " else f"&#{ord(character)};"
        for character in value
    )


def _json_fence(value: Any) -> str:
    text = json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False)
    fence = "```"
    # A fence longer than every backtick run also handles backticks inside strings.
    while fence in text:
        fence += "`"
    return f"{fence}json\n{text}\n{fence}"


def render_markdown(catalog: type[FlagEnum], *, title: str = "Feature flag catalog") -> str:
    """Render a deterministic Markdown catalog with explicit, stable HTML anchors."""
    root = _catalog_tree(catalog)
    lines = [f"# {_markdown_text(title)}", "", f"{root.count} flags", "", "## Flag structure", ""]

    def outline(group: _Group, depth: int = 0) -> None:
        for child in group.children:
            prefix = "    " * depth + "- "
            if isinstance(child, _Group):
                lines.append(prefix + _markdown_text(child.name))
                outline(child, depth + 1)
            else:
                lines.append(
                    prefix + f"[{_markdown_text(child['name'])}](#{_anchor(child['name'])})"
                )

    def descriptions(group: _Group, depth: int = 2) -> None:
        for child in group.children:
            if isinstance(child, _Group):
                lines.extend([f"{'#' * min(depth, 6)} {_markdown_text(child.name)}", ""])
                descriptions(child, depth + 1)
            else:
                lines.extend(
                    [
                        f'<a id="{_anchor(child["name"])}"></a>',
                        "",
                        f"{'#' * min(depth, 6)} {_markdown_text(child['name'])}",
                        "",
                        "\n".join(
                            _markdown_text(line) for line in child["description"].splitlines()
                        ),
                        "",
                        f"Task: {_markdown_text(child['task']) or '—'}",
                        "",
                        "**Default**",
                        "",
                        _json_fence(child["default_value"]),
                        "",
                        "**JSON Schema**",
                        "",
                        _json_fence(child["schema"]),
                        "",
                    ]
                )

    outline(root)
    lines.append("")
    descriptions(root)
    if not root.count:
        lines.extend(["No flags declared.", ""])
    lines.append(
        "Generated by flagcatalog. These definitions do not represent runtime flag states."
    )
    return "\n".join(lines) + "\n"


def _atomic_write(path: Path, content: bytes) -> None:
    temporary: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            dir=path.parent, prefix=f".{path.name}.", delete=False
        ) as stream:
            temporary = Path(stream.name)
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        if path.exists():
            temporary.chmod(path.stat().st_mode)
        os.replace(temporary, path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def main(argv: list[str] | None = None) -> int:
    """Generate documentation; return 0 on success, 1 if stale, 2 on errors."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", help="Importable catalog: package.module:ClassName")
    parser.add_argument("--format", choices=("json", "html", "markdown"), default="json")
    parser.add_argument("-o", "--output", type=Path, required=True)
    parser.add_argument("--title", default="Feature flag catalog")
    parser.add_argument("--check", action="store_true", help="Fail if output is missing or stale")
    parser.add_argument(
        "--validate", action="store_true", help="Validate defaults (validation extra)"
    )
    args = parser.parse_args(argv)
    try:
        module, separator, name = args.target.partition(":")
        if not separator or not module or not name:
            raise ValueError("Expected target in package.module:ClassName form")
        # Like python -m, allow imports from the repository running the command.
        sys.path.insert(0, str(Path.cwd()))
        try:
            catalog = getattr(importlib.import_module(module), name)
        finally:
            sys.path.pop(0)
        if not isinstance(catalog, type) or not issubclass(catalog, FlagEnum):
            raise TypeError("Target must be a FlagEnum subclass")
        if args.validate:
            catalog.validate_defaults()
        if args.format == "json":
            rendered = catalog.to_json() + "\n"
        elif args.format == "html":
            rendered = render_html(catalog, title=args.title)
        else:
            rendered = render_markdown(catalog, title=args.title)
        content = rendered.encode("utf-8")
        if args.check:
            if not args.output.exists() or args.output.read_bytes() != content:
                print(
                    f"Outdated catalog: {args.output}. Regenerate without --check.", file=sys.stderr
                )
                return 1
        else:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            _atomic_write(args.output, content)
    except Exception as exc:
        print(f"flagcatalog: {exc}", file=sys.stderr)
        return 2
    return 0

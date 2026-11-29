import json
import subprocess
import sys

import pytest

from flagcatalog import FlagEnum, flag
from flagcatalog.cli import main, render_html


@pytest.fixture
def target(tmp_path, monkeypatch):
    (tmp_path / "sample_flags.py").write_text(
        "from flagcatalog import FlagEnum, flag\n"
        "class Features(FlagEnum):\n"
        '    A = flag(descr="<script>bad</script>", task="TASK-1")\n'
    )
    monkeypatch.chdir(tmp_path)
    sys.modules.pop("sample_flags", None)
    yield "sample_flags:Features"
    sys.modules.pop("sample_flags", None)


@pytest.mark.parametrize("fmt", ["json", "html", "markdown"])
def test_generate_check_and_stale(target, tmp_path, fmt):
    output = tmp_path / "docs" / f"flags.{fmt}"
    args = [target, "--format", fmt, "-o", str(output)]
    assert main([*args, "--check"]) == 1
    assert not output.exists()
    assert main([*args, "--validate"]) == 0
    original = output.read_bytes()
    assert main([*args, "--check"]) == 0
    assert main(args) == 0
    assert output.read_bytes() == original
    if fmt == "json":
        assert json.loads(original)["flags"][0]["name"] == "a"
    elif fmt == "html":
        assert b"&lt;script&gt;bad&lt;/script&gt;" in original
        assert b"<script>bad</script>" not in original
    output.write_text("stale")
    assert main([*args, "--check"]) == 1
    assert output.read_text() == "stale"


@pytest.mark.parametrize("target", ["bad", "missing_module:Missing", "flagcatalog:flag"])
def test_bad_target(target, tmp_path):
    assert main([target, "-o", str(tmp_path / "out")]) == 2


def test_io_failure(target, tmp_path):
    assert main([target, "-o", str(tmp_path)]) == 2


def test_empty_and_escaped_title():
    rendered = render_html(FlagEnum, title='<img src="x">')
    assert "No flags declared" in rendered
    assert '<img src="x">' not in rendered
    assert "&lt;img" in rendered


def test_grouped_html():
    from flagcatalog import block

    class Features(FlagEnum):
        with block("A & B"):
            A = flag(schema={"type": "string"}, default_value="<value>")

    html = render_html(Features)
    assert "A &amp; B" in html
    assert "&lt;value&gt;" in html


def test_module_entrypoint(target, tmp_path):
    result = subprocess.run(
        [sys.executable, "-m", "flagcatalog", target, "-o", "flags.json"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    assert (tmp_path / "flags.json").exists()


def test_tree_hierarchy_counts_and_reopened_blocks():
    from xml.etree import ElementTree

    from flagcatalog import block

    class Features(FlagEnum):
        ROOT = flag()
        with block("Checkout"):
            FIRST = flag()
            with block("Receipts"):
                EMAIL = flag()
            LAST = flag()
        with block("Operations"), block("Receipts"):
            OTHER = flag()
        with block("Checkout"), block("Receipts"):
            PDF = flag()

    html = render_html(Features)
    # Parse the main fragment to assert actual nesting, not just text presence.
    fragment = html.split("<main>")[1].split("</main>")[0].replace(" open>", ' open="open">')
    root = ElementTree.fromstring(f"<main>{fragment}</main>")
    assert [node.tag for node in root] == ["article", "details", "details"]
    assert root.find("article/h2").text == "root"
    groups = root.findall("details")
    checkout = groups[0]
    assert checkout.find("summary").text == "Checkout"
    assert checkout.find("summary/span").text == "4 flags"
    branch = checkout.find("div")
    assert [node.tag for node in branch] == ["article", "details", "article"]
    receipts = branch.find("details")
    assert receipts.find("summary/span").text == "2 flags"
    assert [node.text for node in receipts.findall("div/article/h2")] == ["email", "pdf"]
    assert groups[1].find("summary/span").text == "1 flag"
    assert groups[1].find("div/details/div/article/h2").text == "other"
    assert render_html(Features) == html


def test_outline_links_resolve_and_are_stable():
    from xml.etree import ElementTree

    from flagcatalog import block

    class Features(FlagEnum):
        ROOT = flag("a b")
        with block("<Group>"):
            A = flag("a-b")
            B = flag('Юникод & "quotes"')

    html = render_html(Features)
    fragment = html.split('<nav aria-label="Flag structure">')[1].split("</main>")[0]
    fragment = fragment.replace("</nav><main>", "").replace(" open>", ' open="open">')
    tree = ElementTree.fromstring(f"<root>{fragment}</root>")
    links = tree.findall(".//a")
    cards = tree.findall(".//article")
    assert len(links) == len(cards) == 3
    assert [link.attrib["href"][1:] for link in links] == [card.attrib["id"] for card in cards]
    assert len({card.attrib["id"] for card in cards}) == 3
    assert tree.find("details/ul/li/details/summary").text == "<Group>"

    class Reordered(FlagEnum):
        A = flag("a-b")
        ROOT = flag("a b")

    other = render_html(Reordered)
    for card in cards[:2]:
        assert f'id="{card.attrib["id"]}"' in other


def test_markdown_hierarchy_links_and_escaping():
    from flagcatalog import block
    from flagcatalog.cli import render_markdown

    class Features(FlagEnum):
        ROOT = flag(descr="<script> & [link](url)\n# heading")
        with block("Outer"), block("Inner"):
            TEXT = flag(schema={"type": "string"}, default_value="``` dangerous")

    result = render_markdown(Features, title="My *flags*")
    assert result.startswith("# My &#42;flags&#42;\n")
    assert "- Outer\n    - Inner\n        - [text](#flag-74657874)" in result
    assert '<a id="flag-74657874"></a>' in result
    assert "## Outer\n\n### Inner\n\n" in result
    assert "````json" in result
    assert "<script>" not in result
    assert "\n&#35; heading" in result
    assert render_markdown(Features, title="My *flags*") == result
    assert "No flags declared." in render_markdown(FlagEnum)


def test_atomic_write_failure_preserves_previous_output(tmp_path, monkeypatch):
    import flagcatalog.cli as cli

    output = tmp_path / "flags.json"
    output.write_bytes(b"previous")

    def fail(*args):
        raise OSError("replacement failed")

    monkeypatch.setattr(cli.os, "replace", fail)
    with pytest.raises(OSError, match="replacement failed"):
        cli._atomic_write(output, b"new")
    assert output.read_bytes() == b"previous"
    assert list(tmp_path.iterdir()) == [output]


def test_markdown_rendered_paragraphs_and_links():
    import markdown

    from flagcatalog.cli import render_markdown

    class Features(FlagEnum):
        A = flag(descr="First paragraph.\n\nSecond <paragraph>.")

    rendered = markdown.markdown(render_markdown(Features), extensions=["fenced_code"])
    from html import unescape

    assert "<p>First paragraph.</p>" in unescape(rendered)
    assert (
        "<p>Second &lt;paragraph&gt;.</p>" in rendered or "Second &#60;paragraph&#62;" in rendered
    )
    assert 'href="#flag-61"' in rendered
    assert 'id="flag-61"' in rendered

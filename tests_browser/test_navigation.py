"""Browser behavior checks, run separately with pytest-playwright and Chromium."""

import pytest

from flagcatalog import FlagEnum, block, flag
from flagcatalog.cli import render_html

# pytest-playwright's base_url fixture still uses a session-scoped instance method.
# Keep the exemption local to this third-party fixture's deprecation.
pytestmark = pytest.mark.filterwarnings(
    "ignore:Session-scoped fixtures defined as instance methods are deprecated:"
    "pytest.PytestRemovedIn10Warning"
)


def test_navigation_reveals_groups_and_moves_focus(page, tmp_path):
    class Flags(FlagEnum):
        with block("Outer"), block("Inner"):
            A = flag(descr="Target flag")

    path = tmp_path / "catalog.html"
    path.write_text(render_html(Flags), encoding="utf-8")
    page.goto(path.as_uri())
    page.locator("main details.group > summary").first.click()
    assert not page.locator("main details.group").first.evaluate("(node) => node.open")
    page.get_by_role("link", name="a", exact=True).click()
    assert page.locator("main details.group").first.evaluate("(node) => node.open")
    assert page.locator("article").evaluate("(node) => document.activeElement === node")
    page.locator("main details.group > summary").first.click()
    page.get_by_role("link", name="a", exact=True).click()
    assert page.locator("article").is_visible()
    page.goto("about:blank")
    page.goto(path.as_uri() + "#flag-61")
    assert page.locator("article").is_visible()
    assert page.locator("article").evaluate("(node) => document.activeElement === node")

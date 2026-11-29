"""Regenerate every example artifact, or check them with --check."""

import argparse
from pathlib import Path

from flagcatalog.cli import main


def regenerate() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    output = Path(__file__).resolve().parent / "generated"
    statuses = []
    for module, catalog, title in [
        ("checkout", "CheckoutFlags", "Checkout feature flags"),
        ("search", "SearchFlags", "Search configuration"),
    ]:
        for fmt in ("json", "html", "markdown"):
            extension = "md" if fmt == "markdown" else fmt
            command = [
                f"examples.{module}:{catalog}",
                "--format",
                fmt,
                "--output",
                str(output / f"{module}.{extension}"),
                "--title",
                title,
            ]
            if args.check:
                command.append("--check")
            statuses.append(main(command))
    return max(statuses)


if __name__ == "__main__":
    raise SystemExit(regenerate())

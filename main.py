#!/usr/bin/env python3
"""Writes one Yelp-style review line, from the dog's point of view."""
import os
import stat

LINE = (
    "4 stars: she paces the kitchen on phone calls, twelve laps around "
    "the island; I follow as pack escort and get paid in one dropped "
    "grape tomato."
)


def main() -> None:
    assert 1 <= len(LINE) <= 199, "line length out of gate range"
    assert LINE.strip(), "line must not be only whitespace"
    out = os.environ.get("ENTRY_OUTPUT", "/output/entry.txt")
    parent = os.path.dirname(out)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(LINE + "\n")
    os.chmod(out, stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP | stat.S_IROTH)


if __name__ == "__main__":
    main()

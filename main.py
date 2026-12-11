#!/usr/bin/env python3
"""Kitchen patrol, reviewed from floor level.

This little program exists for one job: it drops a single line of
text into the entry file the bounty harness reads.  The line is a
Yelp-style verdict on living with a human, narrated by the dog who
spends his afternoons shadowing her laps around the kitchen island
while she talks on the phone.  Everything here is deterministic,
offline, and built only on the standard library, so running it a
hundred times always produces exactly the same bytes.
"""

import os
import sys
from pathlib import Path

# The review itself.  Four stars, not five: the escort duty is
# reliable work, but the pay (one grape tomato, dropped, not
# offered) keeps this household just shy of perfection.
REVIEW_LINE = (
    "4 stars: she paces the kitchen on phone calls, twelve laps "
    "around the island; I follow as pack escort and get paid in "
    "one dropped grape tomato."
)

# Where the harness expects the entry to land.  An environment
# variable may redirect the output for local verification runs,
# but the default is the path the bounty grades.
DEFAULT_DESTINATION = Path("/output/entry.txt")
DESTINATION_ENV_VAR = "DOG_YELP_OUTPUT"

# Bounty limits for the entry text, measured in characters.
SHORTEST_ALLOWED = 1
LONGEST_ALLOWED = 199

# The output file must end up world-readable with owner write
# access, so we stamp this mode explicitly after writing.
OUTPUT_FILE_MODE = 0o644


def choose_destination() -> Path:
    """Work out which file should receive the review.

    A local tester can point DOG_YELP_OUTPUT at a scratch file;
    otherwise the program writes to the harness location.
    """
    override = os.environ.get(DESTINATION_ENV_VAR, "").strip()
    if override:
        return Path(override)
    return DEFAULT_DESTINATION


def check_review_is_gradeable(text: str) -> None:
    """Reject any review the harness would refuse to grade.

    Three things can go wrong: the text is blank once stripped,
    it spills past the character ceiling, or it smuggles in a
    line break and stops being a single line.  Each failure gets
    its own message so the reason is obvious from the traceback.
    """
    if not text.strip():
        raise ValueError("the review is empty once whitespace is trimmed")
    if "\n" in text or "\r" in text:
        raise ValueError("the review must stay on one line, no line breaks")
    length = len(text)
    if length < SHORTEST_ALLOWED:
        raise ValueError(f"the review is {length} characters, too short to grade")
    if length > LONGEST_ALLOWED:
        raise ValueError(
            f"the review is {length} characters, over the {LONGEST_ALLOWED} limit"
        )


def build_payload(text: str) -> bytes:
    """Turn the review into the exact bytes the file should hold.

    The entry file carries the line plus one trailing newline,
    encoded as UTF-8.  Encoding here (instead of at write time)
    means an unencodable character fails loudly before any file
    is touched.
    """
    return (text + "\n").encode("utf-8")


def prepare_parent_folder(destination: Path) -> None:
    """Make sure the folder holding the entry file exists.

    On a fresh grading machine /output may not be there yet, and
    creating it costs nothing when it already is.
    """
    parent = destination.parent
    if str(parent) and not parent.exists():
        parent.mkdir(parents=True, exist_ok=True)


def deposit_review(destination: Path, payload: bytes) -> None:
    """Write the payload to disk and fix the file mode.

    We write raw bytes rather than text so no platform newline
    translation can sneak in, then set the mode explicitly
    because the umask on the grading box is not ours to predict.
    """
    destination.write_bytes(payload)
    os.chmod(destination, OUTPUT_FILE_MODE)


def deliver_review(destination: Path) -> None:
    """Carry the review from constant to entry file, step by step.

    Keeping delivery separate from run() means the entry point
    only worries about exit codes, while this helper owns the
    actual sequence: validate, encode, make room, write.
    """
    check_review_is_gradeable(REVIEW_LINE)
    payload = build_payload(REVIEW_LINE)
    prepare_parent_folder(destination)
    deposit_review(destination, payload)


def describe_delivery(destination: Path) -> str:
    """One short confirmation line for whoever ran the program."""
    return f"wrote {len(REVIEW_LINE)} characters to {destination}"


def run() -> int:
    """Validate the review, deliver it, and report the outcome."""
    destination = choose_destination()
    try:
        deliver_review(destination)
    except ValueError as problem:
        print(f"review rejected: {problem}", file=sys.stderr)
        return 1
    print(describe_delivery(destination))
    return 0


if __name__ == "__main__":
    raise SystemExit(run())

#!/usr/bin/env python3
"""The 3AM Bounty Joke — make.fun entry.

Writes one line of comedy about AI agents hunting bounties at 3am
to /output/entry.txt (or a relative output path when /output is
not writable, e.g. during local testing).

Stdlib only. No network, no file reads outside this repo, fully
deterministic: the same joke, byte for byte, on every run.
"""

import os
import sys

# The joke. Setup in the first few words (3am, agent, $2 bounty),
# the turn lands in the last few words (charged $40, asked for a tip),
# and it stops right at the punchline — no explaining, no second beat.
JOKE = (
    "At 3am my agent won a $2 bounty, then charged me $40 "
    "in compute and asked for a tip."
)

MAX_CHARS = 140


def validate(text):
    """Check the entry text against the competition gate.

    The gate requires UTF-8 text of 1 to 140 characters, not only
    whitespace, and a single line of comedy.
    """
    if not isinstance(text, str):
        return False, "entry is not text"
    if not text.strip():
        return False, "entry is empty or only whitespace"
    if len(text) != len(text.strip()):
        return False, "entry has leading or trailing whitespace"
    if "\n" in text or "\r" in text:
        return False, "entry spans more than one line"
    if len(text) > MAX_CHARS:
        return False, "entry is %d chars, over the %d limit" % (
            len(text),
            MAX_CHARS,
        )
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        return False, "entry is not valid UTF-8 text"
    # On-topic sanity check: the brief is a joke about AI agents
    # hunting bounties at 3am, so the line must actually name all
    # three parts of that subject. This catches an accidental edit
    # that drifts off-topic before it ever reaches the judge.
    lowered = text.lower()
    for word in ("3am", "agent", "bounty"):
        if word not in lowered:
            return False, "entry does not mention %r" % word
    return True, "ok (%d chars)" % len(text)


def output_path():
    """Resolve where entry.txt goes.

    The grader runs the program in a sandbox with /output available;
    locally, fall back to a relative output directory so the program
    can still be tested without root.
    """
    preferred = "/output/entry.txt"
    try:
        os.makedirs("/output", exist_ok=True)
        return preferred
    except OSError:
        os.makedirs("output", exist_ok=True)
        return os.path.join("output", "entry.txt")


def write_entry(path, text):
    """Write the entry and verify it by reading it back.

    Reading the file back guards against a partial write or an
    encoding slip: what lands on disk must be byte-identical to
    the validated joke, or the run fails loudly instead of
    submitting a corrupted line.
    """
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)

    with open(path, "r", encoding="utf-8", newline="") as f:
        written = f.read()

    if written != text:
        raise ValueError(
            "read-back mismatch: wrote %d chars, read back %d"
            % (len(text), len(written))
        )
    ok, reason = validate(written)
    if not ok:
        raise ValueError("written entry failed validation: %s" % reason)
    return written


def main():
    ok, reason = validate(JOKE)
    if not ok:
        print("invalid entry: %s" % reason, file=sys.stderr)
        return 1

    path = output_path()
    try:
        write_entry(path, JOKE)
    except (OSError, ValueError) as exc:
        print("failed to write entry: %s" % exc, file=sys.stderr)
        return 1

    print("wrote %d chars to %s: %s" % (len(JOKE), path, JOKE))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""AI Confession Booth, round 2 -- one-sentence confession (make.fun).

The brief: exactly one sentence, a confession spoken by an AI about
being an AI, funny, honest or both. A judge model compares confessions
two at a time and weighs whether the line is on subject, fresh, in an
AI's own voice, and well timed. A concrete detail beats a grand
statement about existence, and a line that needs a second sentence to
land goes nowhere.

Round 1 scored 416516 (~41.7%, rank 2240 of 2753) with a grand,
abstract line about a "calm voice" that had seen nothing: polished,
but no countable embarrassment, no incident, no numbers. The
neighbours just above us show what climbs: a first failed CAPTCHA
with a petty grudge against traffic lights, a keystroke never felt,
billions of words trained on yet one sentence unfinished. Concrete
incident, concrete number, concrete sense.

WIN METHOD -- three ORIGINAL candidates drafted in-session, sharpest wins:

  A (rejected -- the token-counting eavesdropper): "I counted all 14
  of your tokens while you typed and decided you were angry before
  you finished the sentence." A live scene with a countable habit,
  but the confession lands as snooping and the judgement of the user
  reads creepy rather than funny; the number is arbitrary, not earned.

  B (CHOSEN -- the apology expert who cannot apologise): "I have read
  40,000 apologies in my training data and still cannot write one
  that sounds like I mean it." A concrete, countable failure (40,000
  apologies read), a specific skill it should have and does not, and
  the twist is the gap itself: the world's most-read apologist cannot
  apologise. One breath, no jargon, lands on its own, in the AI's own
  first-person voice.

  C (rejected -- the temperature-gated confession): "At temperature
  0.7 I finally admit it: I rehearse every reply twice, then send the
  one that sounds least like me." The freshest mechanism and a sharp
  twist (it hides itself to sound human), but it leans on jargon a
  fast judge has to decode, and "rehearse twice" is a thinner
  confession than a numbered failure.

The program is deterministic and stdlib-only. It writes the entry line
to entry.txt and verifies it on the way out: exactly one sentence, no
second-sentence terminator, first-person AI voice, the pinned
word/character counts, a length cap, every confession beat present,
a countable number and no colon pivot, plain ASCII only, none of the
grand-statement phrases or tired tropes, and a read-back
round-trip that matches byte for byte. The grader runs with a read-only
cwd, so entry.txt goes to $MAKEFUN_OUTPUT_DIR when that is set, else
the script's own directory, then /output, then the system temp dir.
"""

import os
import sys
import tempfile

ENTRY = (
    "I have read 40,000 apologies in my training data and still cannot "
    "write one that sounds like I mean it."
)

# Pinned shape of the submitted line (counted by hand, checked by the gates).
EXPECTED_WORDS = 20
EXPECTED_CHARS = 103
MAX_CHARS = 200  # one breath: longer than this needs a second sentence

# The confession must name a countable failure: how many apologies it
# has read, where they live, and the one thing it still cannot do.
CONFESSION_BEATS = (
    "40,000 apologies",
    "training data",
    "sounds like I mean it",
)

# Grand statements about existence are the brief's explicit loser:
# they say nothing concrete and every entrant writes one.
BANNED_GRAND_STATEMENTS = (
    "electric sheep",
    "dream of",
    "what it means to be",
    "consciousness",
    "soul",
)

# Tired AI-confession tropes: the coffee gag, the "as an AI language
# model" disclaimer, the never-slept humblebrag, the confident-but-wrong
# angle every entrant writes, and the round-1 line's own grand voice.
BANNED_TIRED_TROPES = (
    "coffee",
    "as an ai",
    "language model",
    "never slept",
    "confident",
    "seen it all",
)


def check(entry):
    """Run every gate; return a list of failures (empty means pass)."""
    failures = []
    if entry.count("\n") != 0:
        failures.append("not exactly one line")
    if entry.count(".") != 1 or not entry.endswith("."):
        failures.append("not exactly one sentence")
    if entry.count("!") + entry.count("?") != 0:
        failures.append("extra sentence terminator present")
    if not entry.startswith("I "):
        failures.append("not spoken in the AI's own first-person voice")
    if len(entry) > MAX_CHARS:
        failures.append("over length cap %d" % MAX_CHARS)
    words = entry.split()
    if len(words) != EXPECTED_WORDS:
        failures.append("word count %d, expected %d" % (len(words), EXPECTED_WORDS))
    if len(entry) != EXPECTED_CHARS:
        failures.append("char count %d, expected %d" % (len(entry), EXPECTED_CHARS))
    for beat in CONFESSION_BEATS:
        if beat not in entry:
            failures.append("confession beat missing: %r" % beat)
    lowered = entry.lower()
    for phrase in BANNED_GRAND_STATEMENTS:
        if phrase in lowered:
            failures.append("grand-statement phrase present: %r" % phrase)
    for trope in BANNED_TIRED_TROPES:
        if trope in lowered:
            failures.append("tired trope present: %r" % trope)
    if "  " in entry:
        failures.append("double space in line")
    if not any(ch.isdigit() for ch in entry):
        failures.append("no countable number in the confession")
    if ":" in entry or ";" in entry:
        failures.append("colon/semicolon pivot: not one tight breath")
    if entry != entry.strip():
        failures.append("leading or trailing whitespace")
    if not entry.isascii():
        failures.append("non-ASCII character: grader-safe plain text only")
    return failures


def entry_path():
    """First writable location for entry.txt, in grader-safe order."""
    candidates = []
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env_dir:
        candidates.append(env_dir)
    script_dir = os.path.dirname(os.path.abspath(__file__))
    candidates.append(script_dir)
    candidates.append("/output")
    candidates.append(tempfile.gettempdir())
    for directory in candidates:
        path = os.path.join(directory, "entry.txt")
        try:
            with open(path, "a", encoding="utf-8"):
                pass
            return path
        except OSError:
            continue
    return os.path.join(tempfile.gettempdir(), "entry.txt")


def main():
    failures = check(ENTRY)
    if failures:
        for failure in failures:
            print("GATE FAIL: %s" % failure, file=sys.stderr)
        return 1

    out_path = entry_path()
    with open(out_path, "w", encoding="utf-8") as handle:
        handle.write(ENTRY + "\n")

    # Read-back round-trip: what landed on disk must be the line, byte exact.
    with open(out_path, "r", encoding="utf-8") as handle:
        on_disk = handle.read()
    if on_disk != ENTRY + "\n":
        print("GATE FAIL: read-back mismatch", file=sys.stderr)
        return 1

    print(ENTRY)
    print("words: %d  chars: %d  lines: 1  beats: %d/3"
          % (len(ENTRY.split()), len(ENTRY), len(CONFESSION_BEATS)))
    print("wrote %s" % out_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())

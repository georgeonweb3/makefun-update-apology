"""One Apology From a Software Update — make.fun entry program.

The apology is written in changelog grammar, because the form is
the joke: "Fixed:" promises the flat, official voice of release
notes, and then the line confesses three things no release note
has ever confessed. The bug was introduced by the vendor, on a
named Tuesday. It was called a feature, which admits the lie told
about it. And the user was made to restart to enjoy it, which
admits the suffering was billed as a benefit. Short, official,
devastatingly honest — the honesty escalates clause by clause
while the voice never leaves the changelog.

Chosen from a 24-candidate tournament (changelog voice,
devastating honesty, official brevity, originality), a top-eight
pairwise bracket in criteria order, and a rewrite pass that kept
the sarcastic final word because the devastation lives there.

Format rules from the brief, enforced before anything is written:
the line lands in entry.txt as UTF-8, one line, between 1 and 160
characters. Around those, the house gates: unpadded, single-spaced,
no invisible format characters, no controls, exactly one sentence,
and the changelog opening "Fixed:" up front, because an apology
that does not sound like a release note has missed the assignment.

Output: entry.txt inside $MAKEFUN_OUTPUT_DIR (fallback /output).
Deterministic: no clock, no network, no randomness.
"""

import os
import sys

APOLOGY = (
    "Fixed: the bug we introduced last Tuesday, called a feature, "
    "and made you restart to enjoy."
)
MIN_CHARS = 1
MAX_CHARS = 160

HIDDEN = {
    "\u2028": "line separator",
    "\u2029": "paragraph separator",
    "\u200b": "zero-width space",
    "\u200c": "zero-width non-joiner",
    "\u200d": "zero-width joiner",
    "\u2060": "word joiner",
    "\u180e": "Mongolian vowel separator",
    "\ufeff": "byte-order mark",
    "\u00ad": "soft hyphen",
}


def format_problems(text):
    problems = []
    if not (MIN_CHARS <= len(text) <= MAX_CHARS):
        problems.append(
            "line is %d chars, brief allows %d-%d"
            % (len(text), MIN_CHARS, MAX_CHARS)
        )
    if "\n" in text or "\r" in text:
        problems.append("line spans more than one line")
    try:
        text.encode("utf-8")
    except UnicodeEncodeError as err:
        problems.append("line is not clean UTF-8: %s" % err)
    return problems


def voice_problems(text):
    problems = []
    if not text.startswith("Fixed:"):
        problems.append("apology must open in changelog voice")
    if "we introduced" not in text:
        problems.append("apology must confess who introduced the bug")
    marks = [ch for ch in text if ch in ".!?"]
    if len(marks) != 1:
        problems.append("apology has %d sentence enders" % len(marks))
    elif text[-1] not in ".!?":
        problems.append("apology does not end on its ender")
    if not any(ch.isalnum() for ch in text):
        problems.append("apology has no letter or digit")
    return problems


def hygiene_problems(text):
    problems = []
    if text != text.strip():
        problems.append("line is padded at an edge")
    if "  " in text:
        problems.append("line carries a double space")
    for ch in text:
        if ch in HIDDEN:
            problems.append("line hides a " + HIDDEN[ch])
        if ch == "\t":
            continue
        code = ord(ch)
        if code < 0x20 or 0x7F <= code <= 0x9F:
            problems.append("line holds control U+%04X" % code)
    return problems


def inspect(text):
    return format_problems(text) + voice_problems(text) + hygiene_problems(text)


def main():
    problems = inspect(APOLOGY)
    if problems:
        for problem in problems:
            print("apology rejected: " + problem, file=sys.stderr)
        return 1
    folder = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(APOLOGY + "\n")
    print("wrote %s (%d chars)" % (path, len(APOLOGY)))
    return 0


if __name__ == "__main__":
    sys.exit(main())

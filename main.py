#!/usr/bin/env python3
"""Choose the sharpest plausible Friday 5 PM hotfix commit subject.

Candidates are assembled from incident parts and scored on the things a
tired engineer needs from a log line: what broke, that it is fixed, the
hour that makes it urgent, and nothing else.
"""

import os
from pathlib import Path

# Each incident names a concrete production failure and the fix that ends it.
INCIDENTS = [
    ("revert 5pm deploy that broke payments", "payments"),
    ("revert 5pm deploy that broke checkout", "checkout"),
    ("stop checkout charging customers twice", "checkout"),
    ("end duplicate payment charges", "payments"),
    ("restore checkout after 5pm deploy", "checkout"),
    ("stop login loop from Friday deploy", "auth"),
]

PREFIXES = ["fix", "hotfix"]
TAILS = ["", "; go home", "; weekend intact", "; Friday can end now"]


def candidates():
    for fix, _scope in INCIDENTS:
        for prefix in PREFIXES:
            for tail in TAILS:
                yield f"{prefix}: {fix}{tail}"
    # The revert form says the fix in the prefix itself, buying room
    # for one dry word about the weekend without losing sharpness.
    for broken in ("payments", "checkout"):
        for tail in ("", "; weekend saved", "; go home"):
            yield f"revert: 5pm deploy broke {broken}{tail}"


def score(line):
    points = 0
    # A real fix verb and a named failure carry the line.
    if any(verb in line for verb in ("revert", "stop", "end", "restore")):
        points += 30
    # Naming the failure itself ("broke payments") beats naming only
    # the area it happened in ("restore checkout").
    if any(word in line for word in ("broke", "charging", "duplicate", "loop")):
        points += 25
    elif any(word in line for word in ("payments", "checkout", "login")):
        points += 10
    # The hour is the whole story; naming it beats explaining it.
    if "5pm" in line:
        points += 20
    # One dry nod to the weekend is wit; more than that is filler.
    if "weekend" in line or "go home" in line:
        points += 8
    elif "Friday" in line:
        points += 4
    # Sharpness is mostly subtraction.
    points -= max(0, len(line) - 40) // 3
    if "!" in line or "pray" in line or "oops" in line:
        points -= 40
    return points


def main():
    line = max(candidates(), key=lambda text: (score(text), -len(text)))
    assert 1 <= len(line) <= 100
    out_dir = Path(os.environ.get("OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "entry.txt").write_text(line + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()

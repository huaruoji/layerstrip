"""Summarize complete S/B/Y classroom listening sessions exported from the comparator."""
import argparse
import csv
import json
import math
from pathlib import Path
import re


ARMS = ("S", "B", "Y")
IDENTITIES = ("sun", "jay", "project-vocalist", "other", "machine")
CUES = ("timbre", "breath", "pitch", "guess")
SESSION_ID = re.compile(r"[0-9a-f]{32}")


def read_session(path):
    with path.open(newline="", encoding="utf-8-sig") as source:
        rows = list(csv.DictReader(source))
    if len(rows) != len(ARMS) or {row.get("clip") for row in rows} != set(ARMS):
        raise ValueError(f"{path}: expected one trial each for S, B and Y")
    if {row.get("order") for row in rows} != {"1", "2", "3"}:
        raise ValueError(f"{path}: trial order must contain 1, 2 and 3")
    session = rows[0].get("session_id")
    if not session or not SESSION_ID.fullmatch(session) or any(row.get("session_id") != session for row in rows):
        raise ValueError(f"{path}: expected one anonymous session ID from the current comparator")
    answers = {}
    for row in rows:
        who, cue = row.get("who"), row.get("cue")
        if who not in IDENTITIES or cue not in CUES:
            raise ValueError(f"{path}: unknown or incomplete response")
        answers[row["clip"]] = (int(row["order"]), who, cue)
    return session, answers


def proportion(count, total):
    """Return the observed proportion and Wilson 95% interval."""
    z = 1.959963984540054
    p = count / total
    denominator = 1 + z * z / total
    center = (p + z * z / (2 * total)) / denominator
    width = z * math.sqrt(p * (1 - p) / total + z * z / (4 * total * total)) / denominator
    return {
        "count": count, "proportion": round(p, 4),
        "wilson_95": [round(max(0, center - width), 4), round(min(1, center + width), 4)],
    }


def summarize(paths):
    sessions = {}
    for path in paths:
        session, answers = read_session(path)
        if session in sessions and sessions[session] != answers:
            raise ValueError(f"{path}: conflicting exports for the same session")
        sessions[session] = answers

    total = len(sessions)
    output = {"sessions": total, "duplicate_exports": len(paths) - total, "clips": {}}
    for arm in ARMS:
        responses = [session[arm] for session in sessions.values()]
        output["clips"][arm] = {
            "n": total,
            "perceived_identity": {
                key: proportion(sum(who == key for _, who, _ in responses), total)
                for key in IDENTITIES
            },
            "reported_cue": {
                key: proportion(sum(cue == key for _, _, cue in responses), total)
                for key in CUES
            },
        }
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path, nargs="+")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    try:
        summary = summarize(args.csv)
    except (OSError, ValueError) as error:
        parser.error(str(error))

    report = json.dumps(summary, indent=2) + "\n"
    if args.out:
        args.out.write_text(report, encoding="utf-8")
    else:
        print(report, end="")


if __name__ == "__main__":
    main()

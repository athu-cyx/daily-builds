"""Check a JSON array of single-answer questions. Python 3.9+."""
import argparse
import json
import sys
from pathlib import Path
from unicodedata import normalize


def clean(value):
    # Preserve mathematical case and exponents (x² and x2 are distinct).
    if not isinstance(value, str):
        return ""
    return " ".join(normalize("NFC", value).split())


def validate(paper):
    """Return all structural errors with one-based question numbers."""
    if not isinstance(paper, list) or not paper:
        return ["Expected a non-empty JSON array of questions"]
    errors = []
    for number, row in enumerate(paper, 1):
        label = f"Q{number}: "
        if not isinstance(row, dict):
            errors.append(label + "expected an object")
            continue
        if not clean(row.get("question")):
            errors.append(label + "missing question text")
        choices = row.get("options")
        if not isinstance(choices, list) or not 2 <= len(choices) <= 26:
            errors.append(label + "provide 2 to 26 options")
            continue
        seen = {}
        for index, raw in enumerate(choices):
            key = chr(65 + index)
            option = clean(raw)
            if not option:
                errors.append(label + f"option {key} needs non-blank text")
            elif option in seen:
                errors.append(label + f"option {key} duplicates {seen[option]}")
            else:
                seen[option] = key
        answer = clean(row.get("answer"))
        if len(answer) != 1 or not answer.isascii() or not 'A' <= answer.upper() <= chr(64 + len(choices)):
            errors.append(label + f"answer must be A to {chr(64 + len(choices))}")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    args = parser.parse_args()
    try:
        paper = json.loads(args.file.read_text(encoding="utf-8-sig"))
    except (ValueError, OSError) as error:
        print(f"Cannot read paper: {error}", file=sys.stderr)
        return 2
    errors = validate(paper)
    for error in errors:
        print(error)
    if errors:
        print(f"{len(errors)} issue(s)")
        return 1
    print(f"{len(paper)} question(s) passed structural checks")
    return 0


if __name__ == "__main__":
    sys.exit(main())

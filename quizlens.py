"""Summarize anonymous multiple-choice responses offline."""
import argparse
import csv
from collections import Counter


def read_counts(stream):
    rows = csv.reader(stream, strict=True)
    key = [cell.strip().upper() for cell in next(rows, [])]
    choices = {"A", "B", "C", "D"}
    if not key or not set(key) <= choices:
        raise ValueError("row 1 must contain an answer key with letters A-D")

    counts = [Counter() for _ in key]
    total = 0
    for row_number, row in enumerate(rows, 2):
        if len(row) != len(key):
            raise ValueError(f"row {row_number} needs {len(key)} columns")
        for column, cell in enumerate(row, 1):
            answer = cell.strip().upper()
            if answer and answer not in choices:
                raise ValueError(f"row {row_number}, column {column} needs A-D or blank")
            counts[column - 1][answer] += 1
        total += 1
    if not total:
        raise ValueError("at least one response is required")

    return key, counts, total


def analyze(stream):
    key, counts, total = read_counts(stream)
    choices = set("ABCD")
    report = []
    for i, (correct, tally) in enumerate(zip(key, counts), 1):
        wrong = choices - {correct}
        peak = max(tally[x] for x in wrong)
        leaders = sorted(x for x in wrong if peak and tally[x] == peak)
        top = f"{'/'.join(leaders)} ({peak} each)" if len(leaders) > 1 else (
            f"{leaders[0]} ({peak})" if leaders else "-"
        )
        hits = tally[correct]
        report.append(f"Q{i}  {hits}/{total} ({hits / total:.1%})  "
                      f"skipped {tally['']}  top wrong {top}")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("responses", help="CSV with answer key in the first row")
    parser.add_argument("--html", metavar="FILE", help="create a new offline dashboard")
    args = parser.parse_args()
    try:
        with open(args.responses, encoding="utf-8-sig", newline="") as stream:
            if not args.html:
                print(*analyze(stream), sep="\n")
                return
            from dashboard import render
            page = render(*read_counts(stream))
        with open(args.html, "x", encoding="utf-8") as output:
            output.write(page)
    except (OSError, ValueError, csv.Error) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()

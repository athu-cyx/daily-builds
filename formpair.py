"""Build two offline exam forms from a bank of matched questions."""
import argparse
import csv
from collections import defaultdict
from typing import NamedTuple


class Item(NamedTuple):
    code: str
    topic: str
    marks: int
    success_pct: int

    @property
    def weight(self):
        """Expected score in hundredths of a mark, assuming all-or-nothing grading."""
        return self.marks * self.success_pct


def read_bank(stream):
    rows = csv.reader(stream, strict=True)
    if next(rows, None) != ["id", "topic", "marks", "success_pct"]:
        raise ValueError("expected header id,topic,marks,success_pct")
    groups = defaultdict(list)
    seen = set()
    for line, row in enumerate(rows, 2):
        if len(row) != 4:
            raise ValueError(f"row {line} needs four columns")
        code, topic, marks, rate = (cell.strip() for cell in row)
        if not code or not topic or code.casefold() in seen:
            raise ValueError(f"row {line} needs a unique ID and a topic")
        if not marks.isdecimal() or not 1 <= int(marks) <= 100:
            raise ValueError(f"row {line} needs 1 to 100 marks")
        if not rate.isdecimal() or not 0 <= int(rate) <= 100:
            raise ValueError(f"row {line} needs a whole success percentage from 0 to 100")
        seen.add(code.casefold())
        groups[topic, int(marks)].append(Item(code, topic, int(marks), int(rate)))
    if not groups:
        raise ValueError("the bank is empty")
    if sum(item.marks for group in groups.values() for item in group) > 2000:
        raise ValueError("bank exceeds 2,000 total marks")
    pairs = []
    for key, group in sorted(groups.items()):
        if len(group) % 2:
            raise ValueError(f"need an even count for {key[0]} ({key[1]} marks)")
        group.sort(key=lambda item: (item.success_pct, item.code))
        pairs.extend(zip(group[::2], group[1::2]))
    return pairs


def split(pairs):
    """Minimize the score gap over the two orientations of each fixed pair."""
    # Start with the lower estimate on A. Swapping a pair transfers its
    # difference to A and removes the same amount from B.
    deltas = [high.weight - low.weight for low, high in pairs]
    target = sum(deltas) // 2
    # Complementary subsets mirror each other, so stop at the midpoint.
    reachable = 1
    mask = (1 << (target + 1)) - 1
    history = []
    for delta in deltas:
        history.append(reachable)
        reachable |= (reachable << delta) & mask
    best = reachable.bit_length() - 1
    result = list(pairs)
    for i in reversed(range(len(pairs))):
        if not (history[i] >> best) & 1:
            result[i] = pairs[i][::-1]
            best -= deltas[i]
    return result


def report(stream):
    rows = split(read_bank(stream))
    marks = sum(a.marks for a, _ in rows)
    a_score = sum(a.weight for a, _ in rows)
    b_score = sum(b.weight for _, b in rows)
    lines = ["Topic | Marks | Form A | Form B"]
    lines.extend(f"{a.topic} | {a.marks} | {a.code} | {b.code}" for a, b in rows)
    lines.append(f"Per form | Questions {len(rows)} | Marks {marks}")
    lines.append(f"Expected marks A {a_score/100:.2f}, B {b_score/100:.2f}, "
                 f"gap {abs(a_score-b_score)/100:.2f}")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bank", help="CSV item bank with aggregate success rates")
    args = parser.parse_args()
    try:
        with open(args.bank, encoding="utf-8-sig", newline="") as stream:
            print(report(stream))
    except (OSError, ValueError, csv.Error) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()

import io
import itertools
import random
import subprocess
import sys
import unittest
from pathlib import Path

from formpair import read_bank, report, split

ROOT = Path(__file__).resolve().parent
HEADER = "id,topic,marks,success_pct\n"


def gap(rows):
    return abs(sum(a.weight - b.weight for a, b in rows))


class FormPairTests(unittest.TestCase):
    def test_demo_and_coverage(self):
        with (ROOT / "bank.csv").open(encoding="utf-8") as stream:
            pairs = read_bank(stream)
        forms = split(pairs)
        self.assertEqual(gap(pairs), 30)
        self.assertEqual(gap(forms), 0)
        self.assertEqual(sum(a.marks for a, b in forms), 8)
        self.assertCountEqual([x.code for row in forms for x in row],
                              "A1 A2 A3 A4 G1 G2 G3 G4 P1 P2".split())
        for a, b in forms:
            self.assertEqual((a.topic, a.marks), (b.topic, b.marks))

    def test_matches_exhaustive_search(self):
        rng = random.Random(123)
        for n in range(1, 9):
            for trial in range(12):
                data = "".join(f"Q{i},T{i//2},{1+i//2%4},{rng.randrange(101)}\n"
                               for i in range(2*n))
                pairs = read_bank(io.StringIO(HEADER + data))
                optimum = min(gap(rows) for rows in itertools.product(
                    *((p, p[::-1]) for p in pairs)))
                self.assertEqual(gap(split(pairs)), optimum, (n, trial))

    def test_order_and_ties(self):
        lines = ["X,T,1,100", "Y,T,1,100", "Z,T,1,0", "W,T,1,0"]
        def build(rows):
            return report(io.StringIO(HEADER + "\n".join(rows)))
        self.assertEqual(build(lines), build(reversed(lines)))
        self.assertIn("T | 1 | W | Z", build(lines))

    def test_unavoidable_gap(self):
        text = report(io.StringIO(HEADER + "X,T,3,39\nY,T,3,42\n"))
        self.assertIn("gap 0.09", text)

    def test_invalid_banks(self):
        for body in ["", "A,T,1,50", "A,T,1,50\na,T,1,50", "A,T,1,50\nB,T,2,50",
                     "A,T,1,50\nB,U,1,50", "A,T,1", "A,,1,10\nB,,1,10",
                     "A,T,0,50\nB,T,0,50", "A,T,1,101\nB,T,1,0",
                     "A,T,1,2.5\nB,T,1,3",
                     "".join(f"Q{i},T,100,50\n" for i in range(22))]:
            with self.subTest(body=body), self.assertRaises(ValueError):
                report(io.StringIO(HEADER + body))

    def test_cli_failure_has_no_partial_output(self):
        result = subprocess.run([sys.executable, str(ROOT / "formpair.py"),
                                 str(ROOT / "responses.csv")], capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertIn("expected header", result.stderr)


if __name__ == "__main__":
    unittest.main()

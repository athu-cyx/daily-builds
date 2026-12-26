import csv
from io import StringIO
from pathlib import Path
import unittest

from quizlens import analyze


class QuizLensTests(unittest.TestCase):
    def test_demo(self):
        with Path(__file__).with_name("responses.csv").open(newline="") as data:
            self.assertEqual(analyze(data), [
                "Q1  2/4 (50.0%)  skipped 0  top wrong B/C (1 each)",
                "Q2  1/4 (25.0%)  skipped 0  top wrong D (2)",
                "Q3  3/4 (75.0%)  skipped 1  top wrong -",
            ])

    def test_normalization(self):
        self.assertEqual(analyze(StringIO(" a \nA\na\n")),
                         ["Q1  2/2 (100.0%)  skipped 0  top wrong -"])

    def test_all_skipped(self):
        self.assertEqual(analyze(StringIO('A\n""\n')),
                         ["Q1  0/1 (0.0%)  skipped 1  top wrong -"])

    def test_missing_or_bad_key(self):
        for data in ("", "A,\nA,B", "AA\nA", "X\nA"):
            with self.subTest(data=data), self.assertRaisesRegex(ValueError, "key"):
                analyze(StringIO(data))

    def test_no_responses(self):
        with self.assertRaisesRegex(ValueError, "response"):
            analyze(StringIO("A,B\n"))

    def test_width(self):
        for row in ("A", "A,B,C"):
            with self.subTest(row=row), self.assertRaisesRegex(ValueError, "row 2"):
                analyze(StringIO("A,B\n" + row))

    def test_bad_choice_location(self):
        with self.assertRaisesRegex(ValueError, "row 3, column 2"):
            analyze(StringIO("A,B\nA,B\nC,AB"))

    def test_bad_quotes(self):
        with self.assertRaises(csv.Error):
            analyze(StringIO('A\n"A'))


if __name__ == "__main__":
    unittest.main()

from io import StringIO
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from dashboard import render
from quizlens import read_counts


def page(csv_text):
    return render(*read_counts(StringIO(csv_text)))


class DashboardTests(unittest.TestCase):
    def test_order_and_totals(self):
        html = page("A,B,C\nA,A,C\nA,,B")
        self.assertIn("<strong>50.0%</strong>", html)
        self.assertIn("<strong>1/6</strong>", html)
        self.assertLess(html.index("Q2 "), html.index("Q3 "))
        self.assertLess(html.index("Q3 "), html.index("Q1 "))
        self.assertIn("0 correct · 1 wrong · 1 skipped", html)

    def test_all_skipped(self):
        self.assertIn("0 correct · 0 wrong · 1 skipped", page('B\n""'))

    def test_ties_and_options(self):
        html = page("A,B\na,b")
        self.assertLess(html.index("Q1 "), html.index("Q2 "))
        self.assertIn("Key B", html)
        self.assertIn("B 1", html)
        self.assertNotIn("https:", html)

    def run_cli(self, data, existing=False):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "input.csv"
            source.write_text(data, encoding="utf-8")
            target = Path(tmp) / "report.html"
            if existing:
                target.write_text("keep")
            result = subprocess.run(
                [sys.executable, "-B", str(Path(__file__).with_name("quizlens.py")),
                 str(source), "--html", str(target)], capture_output=True)
            return result.returncode, target.read_text("utf-8") if target.exists() else None

    def test_cli(self):
        status, html = self.run_cli("A\nA")
        self.assertEqual(status, 0)
        self.assertIn("100.0%", html)

    def test_bad_input_creates_nothing(self):
        self.assertEqual(self.run_cli("A\nX"), (2, None))

    def test_overwrite_refused(self):
        self.assertEqual(self.run_cli("A\nA", existing=True), (2, "keep"))

import unittest
from papercheck import validate


class PaperTests(unittest.TestCase):
    def check(self, options, answer="A"):
        return validate([dict(question="Choose a value", options=options, answer=answer)])

    def test_math(self):
        self.assertEqual(self.check(["x²", "x2", "X²"], " c "), [])

    def test_spacing(self):
        self.assertEqual(self.check(["2 kg", " 2  kg "]), ["Q1: option B duplicates A"])

    def test_unicode(self):
        self.assertEqual(len(self.check(["Café", "Cafe\u0301"])), 1)

    def test_keys(self):
        for key in (None, 1, "AA", "C", "", " "):
            with self.subTest(key=key):
                self.assertEqual(len(self.check(["1", "2"], key)), 1)

    def test_bad_shapes(self):
        for data in ([], {}, [None], [dict(question="q", options=[1])]):
            self.assertTrue(validate(data))

    def test_multiple_errors(self):
        self.assertEqual(len(validate([{}, dict(options=[" ", "a"], answer="Z")])), 5)

    def test_z(self):
        self.assertFalse(self.check(list("abcdefghijklmnopqrstuvwxyz"), "Z"))

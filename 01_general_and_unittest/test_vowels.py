import unittest
from vowels import count_vowels


class TestCountVowels(unittest.TestCase):
    def test_simple(self):
        self.assertEqual(2, count_vowels("мама"))

    def test_uppercase(self):
        self.assertEqual(3, count_vowels("АЕІ"))

    def test_no_vowels(self):
        self.assertEqual(0, count_vowels("бвг"))

    def test_empty(self):
        self.assertEqual(0, count_vowels(""))

    def test_digits(self):
        self.assertEqual(0, count_vowels("12345"))

    def test_digits_and_letters(self):
        self.assertEqual(1, count_vowels("а123"))

    def test_ukrainian_letters(self):
        self.assertEqual(4, count_vowels("їжак єнот"))  # ї, а, є, о


if __name__ == "__main__":
    unittest.main(verbosity=2)

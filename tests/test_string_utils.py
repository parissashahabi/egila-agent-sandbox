"""
Unit tests for src/string_utils.py
"""
import unittest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.string_utils import (
    reverse,
    is_palindrome,
    word_count,
    capitalize_words,
    truncate,
    count_occurrences,
)


class TestReverse(unittest.TestCase):
    def test_reverse_regular_string(self):
        self.assertEqual(reverse("hello"), "olleh")

    def test_reverse_single_character(self):
        self.assertEqual(reverse("a"), "a")

    def test_reverse_empty_string(self):
        self.assertEqual(reverse(""), "")

    def test_reverse_palindrome(self):
        self.assertEqual(reverse("racecar"), "racecar")

    def test_reverse_string_with_spaces(self):
        self.assertEqual(reverse("ab cd"), "dc ba")

    def test_reverse_numeric_string(self):
        self.assertEqual(reverse("12345"), "54321")


class TestIsPalindrome(unittest.TestCase):
    def test_simple_palindrome(self):
        self.assertTrue(is_palindrome("racecar"))

    def test_palindrome_case_insensitive(self):
        self.assertTrue(is_palindrome("RaceCar"))

    def test_palindrome_with_spaces(self):
        self.assertTrue(is_palindrome("a man a plan a canal panama".replace(" ", "")))
        self.assertTrue(is_palindrome("never odd or even"))

    def test_not_a_palindrome(self):
        self.assertFalse(is_palindrome("hello"))

    def test_single_character_is_palindrome(self):
        self.assertTrue(is_palindrome("z"))

    def test_empty_string_is_palindrome(self):
        self.assertTrue(is_palindrome(""))

    def test_two_same_chars_palindrome(self):
        self.assertTrue(is_palindrome("aa"))

    def test_two_different_chars_not_palindrome(self):
        self.assertFalse(is_palindrome("ab"))


class TestWordCount(unittest.TestCase):
    def test_word_count_normal_sentence(self):
        self.assertEqual(word_count("hello world"), 2)

    def test_word_count_single_word(self):
        self.assertEqual(word_count("hello"), 1)

    def test_word_count_empty_string(self):
        self.assertEqual(word_count(""), 0)

    def test_word_count_only_spaces(self):
        self.assertEqual(word_count("   "), 0)

    def test_word_count_multiple_spaces_between_words(self):
        self.assertEqual(word_count("one  two   three"), 3)

    def test_word_count_with_newlines(self):
        self.assertEqual(word_count("one\ntwo\nthree"), 3)


class TestCapitalizeWords(unittest.TestCase):
    def test_capitalize_all_lowercase(self):
        self.assertEqual(capitalize_words("hello world"), "Hello World")

    def test_capitalize_already_capitalized(self):
        self.assertEqual(capitalize_words("Hello World"), "Hello World")

    def test_capitalize_empty_string(self):
        self.assertEqual(capitalize_words(""), "")

    def test_capitalize_single_word(self):
        self.assertEqual(capitalize_words("python"), "Python")

    def test_capitalize_mixed_case(self):
        # title() lowercases letters after the first in each word.
        self.assertEqual(capitalize_words("hELLO wORLD"), "Hello World")


class TestTruncate(unittest.TestCase):
    # ── happy path ───────────────────────────────────────────────────────────
    def test_truncate_long_string(self):
        self.assertEqual(truncate("hello world", 5), "hello...")

    def test_truncate_exact_length(self):
        self.assertEqual(truncate("hello", 5), "hello")

    def test_truncate_short_string(self):
        self.assertEqual(truncate("hi", 10), "hi")

    def test_truncate_custom_suffix(self):
        self.assertEqual(truncate("hello world", 5, suffix="!"), "hello!")

    def test_truncate_empty_suffix(self):
        self.assertEqual(truncate("hello world", 5, suffix=""), "hello")

    # ── edge cases ───────────────────────────────────────────────────────────
    def test_truncate_zero_max_length(self):
        self.assertEqual(truncate("hello", 0), "...")

    def test_truncate_empty_string(self):
        self.assertEqual(truncate("", 5), "")

    # ── error conditions ─────────────────────────────────────────────────────
    def test_truncate_negative_max_length_raises(self):
        with self.assertRaises(ValueError):
            truncate("hello", -1)


class TestCountOccurrences(unittest.TestCase):
    # ── happy path ───────────────────────────────────────────────────────────
    def test_count_single_occurrence(self):
        self.assertEqual(count_occurrences("hello world", "world"), 1)

    def test_count_multiple_occurrences(self):
        self.assertEqual(count_occurrences("banana", "an"), 2)

    def test_count_no_occurrence(self):
        self.assertEqual(count_occurrences("hello", "xyz"), 0)

    def test_count_case_sensitive(self):
        self.assertEqual(count_occurrences("Hello hello", "hello"), 1)

    # ── edge cases ───────────────────────────────────────────────────────────
    def test_count_in_empty_string(self):
        self.assertEqual(count_occurrences("", "a"), 0)

    def test_count_entire_string_matches(self):
        self.assertEqual(count_occurrences("abc", "abc"), 1)

    # ── error conditions ─────────────────────────────────────────────────────
    def test_count_empty_substring_raises(self):
        with self.assertRaises(ValueError):
            count_occurrences("hello", "")


if __name__ == "__main__":
    unittest.main()

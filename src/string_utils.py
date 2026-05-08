"""
String utility functions for common text-processing tasks.
"""


def reverse(s):
    """Return the reverse of string s."""
    return s[::-1]


def is_palindrome(s):
    """
    Return True if s reads the same forwards and backwards
    (case-insensitive, ignoring spaces).
    """
    cleaned = s.replace(" ", "").lower()
    return cleaned == cleaned[::-1]


def word_count(s):
    """Return the number of words in string s."""
    return len(s.split()) if s.strip() else 0


def capitalize_words(s):
    """Return s with the first letter of every word capitalised."""
    return s.title()


def truncate(s, max_length, suffix="..."):
    """
    Return s truncated to max_length characters.
    If truncated, append suffix.

    Raises:
        ValueError: if max_length is negative.
    """
    if max_length < 0:
        raise ValueError("max_length must be non-negative")
    if len(s) <= max_length:
        return s
    return s[:max_length] + suffix


def count_occurrences(s, substring):
    """
    Return the number of non-overlapping occurrences of substring in s.

    Raises:
        ValueError: if substring is empty.
    """
    if substring == "":
        raise ValueError("substring must not be empty")
    return s.count(substring)

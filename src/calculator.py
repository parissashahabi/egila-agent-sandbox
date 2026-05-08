"""
Simple calculator module providing basic arithmetic operations.
"""


def add(a, b):
    """Return the sum of a and b."""
    return a + b


def subtract(a, b):
    """Return the difference of a and b."""
    return a - b


def multiply(a, b):
    """Return the product of a and b."""
    return a * b


def divide(a, b):
    """
    Return the quotient of a divided by b.

    Raises:
        ValueError: if b is zero.
    """
    if b == 0:
        raise ValueError("Cannot divide by zero")
    return a / b


def power(base, exponent):
    """Return base raised to the given exponent."""
    return base ** exponent


def factorial(n):
    """
    Return n! (n factorial).

    Raises:
        ValueError: if n is negative.
        TypeError: if n is not an integer.
    """
    if not isinstance(n, int):
        raise TypeError("factorial requires a non-negative integer")
    if n < 0:
        raise ValueError("factorial is not defined for negative numbers")
    result = 1
    for i in range(2, n + 1):
        result *= i
    return result

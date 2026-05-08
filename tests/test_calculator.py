"""
Unit tests for src/calculator.py
"""
import unittest
import sys
import os

# Allow imports from the project root when tests are run directly.
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.calculator import add, subtract, multiply, divide, power, factorial


class TestAdd(unittest.TestCase):
    # ── happy path ──────────────────────────────────────────────────────────
    def test_add_two_positive_integers(self):
        self.assertEqual(add(2, 3), 5)

    def test_add_two_negative_integers(self):
        self.assertEqual(add(-4, -6), -10)

    def test_add_positive_and_negative(self):
        self.assertEqual(add(10, -3), 7)

    def test_add_floats(self):
        self.assertAlmostEqual(add(1.1, 2.2), 3.3, places=10)

    # ── edge cases ───────────────────────────────────────────────────────────
    def test_add_zero(self):
        self.assertEqual(add(0, 0), 0)

    def test_add_large_numbers(self):
        self.assertEqual(add(10**18, 1), 10**18 + 1)

    def test_add_strings_concatenates(self):
        # Python's + operator concatenates strings; the function should too.
        self.assertEqual(add("hello, ", "world"), "hello, world")


class TestSubtract(unittest.TestCase):
    def test_subtract_two_positive_integers(self):
        self.assertEqual(subtract(10, 3), 7)

    def test_subtract_resulting_in_negative(self):
        self.assertEqual(subtract(3, 10), -7)

    def test_subtract_same_numbers(self):
        self.assertEqual(subtract(5, 5), 0)

    def test_subtract_floats(self):
        self.assertAlmostEqual(subtract(5.5, 2.2), 3.3, places=10)

    def test_subtract_zero(self):
        self.assertEqual(subtract(7, 0), 7)


class TestMultiply(unittest.TestCase):
    def test_multiply_two_positives(self):
        self.assertEqual(multiply(3, 4), 12)

    def test_multiply_positive_and_negative(self):
        self.assertEqual(multiply(3, -4), -12)

    def test_multiply_two_negatives(self):
        self.assertEqual(multiply(-3, -4), 12)

    def test_multiply_by_zero(self):
        self.assertEqual(multiply(99, 0), 0)

    def test_multiply_by_one(self):
        self.assertEqual(multiply(7, 1), 7)

    def test_multiply_floats(self):
        self.assertAlmostEqual(multiply(2.5, 4.0), 10.0, places=10)


class TestDivide(unittest.TestCase):
    # ── happy path ───────────────────────────────────────────────────────────
    def test_divide_exact(self):
        self.assertEqual(divide(10, 2), 5.0)

    def test_divide_produces_float(self):
        self.assertAlmostEqual(divide(7, 2), 3.5, places=10)

    def test_divide_negative_numerator(self):
        self.assertAlmostEqual(divide(-9, 3), -3.0, places=10)

    def test_divide_both_negative(self):
        self.assertAlmostEqual(divide(-8, -4), 2.0, places=10)

    def test_divide_zero_numerator(self):
        self.assertEqual(divide(0, 5), 0.0)

    # ── error conditions ─────────────────────────────────────────────────────
    def test_divide_by_zero_raises_value_error(self):
        with self.assertRaises(ValueError) as ctx:
            divide(10, 0)
        self.assertIn("zero", str(ctx.exception).lower())

    def test_divide_by_zero_float_raises_value_error(self):
        with self.assertRaises(ValueError):
            divide(1.5, 0.0)


class TestPower(unittest.TestCase):
    def test_positive_base_positive_exponent(self):
        self.assertEqual(power(2, 10), 1024)

    def test_base_zero(self):
        self.assertEqual(power(0, 5), 0)

    def test_exponent_zero(self):
        self.assertEqual(power(99, 0), 1)

    def test_negative_base_even_exponent(self):
        self.assertEqual(power(-2, 2), 4)

    def test_negative_base_odd_exponent(self):
        self.assertEqual(power(-2, 3), -8)

    def test_fractional_exponent(self):
        self.assertAlmostEqual(power(4, 0.5), 2.0, places=10)

    def test_negative_exponent(self):
        self.assertAlmostEqual(power(2, -1), 0.5, places=10)


class TestFactorial(unittest.TestCase):
    # ── happy path ───────────────────────────────────────────────────────────
    def test_factorial_zero(self):
        self.assertEqual(factorial(0), 1)

    def test_factorial_one(self):
        self.assertEqual(factorial(1), 1)

    def test_factorial_small(self):
        self.assertEqual(factorial(5), 120)

    def test_factorial_larger(self):
        self.assertEqual(factorial(10), 3628800)

    # ── edge cases ───────────────────────────────────────────────────────────
    def test_factorial_large_number(self):
        # Python handles arbitrary-precision integers.
        result = factorial(20)
        self.assertEqual(result, 2432902008176640000)

    # ── error conditions ─────────────────────────────────────────────────────
    def test_factorial_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            factorial(-1)

    def test_factorial_float_raises_type_error(self):
        with self.assertRaises(TypeError):
            factorial(3.5)

    def test_factorial_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            factorial("five")


if __name__ == "__main__":
    unittest.main()

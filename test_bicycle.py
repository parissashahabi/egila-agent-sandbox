"""
test_bicycle.py - Unit tests for the Bicycle class.
Uses the standard library unittest module (no extra dependencies needed).
"""

import unittest
from bicycle import Bicycle


# ---------------------------------------------------------------------------
# Construction
# ---------------------------------------------------------------------------

class TestBicycleConstruction(unittest.TestCase):
    def test_default_values(self):
        bike = Bicycle()
        self.assertEqual(bike.brand, "Generic")
        self.assertEqual(bike.model, "City Bike")
        self.assertEqual(bike.gear_count, 21)
        self.assertEqual(bike.wheel_size_inches, 26.0)
        self.assertEqual(bike.color, "black")
        self.assertEqual(bike.current_gear, 1)
        self.assertEqual(bike.speed_kmh, 0.0)
        self.assertFalse(bike.is_moving)

    def test_custom_values(self):
        bike = Bicycle(brand="Trek", model="FX 3", gear_count=7,
                       wheel_size_inches=28.0, color="red")
        self.assertEqual(bike.brand, "Trek")
        self.assertEqual(bike.model, "FX 3")
        self.assertEqual(bike.gear_count, 7)
        self.assertEqual(bike.wheel_size_inches, 28.0)
        self.assertEqual(bike.color, "red")

    def test_invalid_gear_count_raises(self):
        with self.assertRaises(ValueError):
            Bicycle(gear_count=0)

    def test_invalid_wheel_size_raises(self):
        with self.assertRaises(ValueError):
            Bicycle(wheel_size_inches=-1)


# ---------------------------------------------------------------------------
# Gear shifting
# ---------------------------------------------------------------------------

class TestGearShifting(unittest.TestCase):
    def test_shift_up(self):
        bike = Bicycle(gear_count=3)
        bike.shift_up()
        self.assertEqual(bike.current_gear, 2)

    def test_shift_up_at_max_stays(self):
        bike = Bicycle(gear_count=3)
        bike.current_gear = 3
        bike.shift_up()
        self.assertEqual(bike.current_gear, 3)

    def test_shift_down(self):
        bike = Bicycle(gear_count=3)
        bike.current_gear = 2
        bike.shift_down()
        self.assertEqual(bike.current_gear, 1)

    def test_shift_down_at_min_stays(self):
        bike = Bicycle(gear_count=3)
        bike.shift_down()
        self.assertEqual(bike.current_gear, 1)


# ---------------------------------------------------------------------------
# Pedalling
# ---------------------------------------------------------------------------

class TestPedalling(unittest.TestCase):
    def test_pedal_increases_speed(self):
        bike = Bicycle()
        bike.pedal(effort=1.0)
        self.assertGreater(bike.speed_kmh, 0)

    def test_pedal_sets_is_moving(self):
        bike = Bicycle()
        bike.pedal(effort=1.0)
        self.assertTrue(bike.is_moving)

    def test_higher_gear_gives_more_speed(self):
        bike_low = Bicycle(gear_count=10)
        bike_low.current_gear = 1
        bike_low.pedal(effort=1.0)

        bike_high = Bicycle(gear_count=10)
        bike_high.current_gear = 10
        bike_high.pedal(effort=1.0)

        self.assertGreater(bike_high.speed_kmh, bike_low.speed_kmh)

    def test_pedal_invalid_effort_raises(self):
        bike = Bicycle()
        with self.assertRaises(ValueError):
            bike.pedal(effort=0)


# ---------------------------------------------------------------------------
# Braking
# ---------------------------------------------------------------------------

class TestBraking(unittest.TestCase):
    def test_brake_reduces_speed(self):
        bike = Bicycle()
        bike.pedal(effort=5.0)
        speed_before = bike.speed_kmh
        bike.brake(force=1.0)
        self.assertLess(bike.speed_kmh, speed_before)

    def test_brake_never_negative(self):
        bike = Bicycle()
        bike.brake(force=100.0)
        self.assertEqual(bike.speed_kmh, 0.0)

    def test_brake_invalid_force_raises(self):
        bike = Bicycle()
        with self.assertRaises(ValueError):
            bike.brake(force=-1)


# ---------------------------------------------------------------------------
# Stop
# ---------------------------------------------------------------------------

class TestStop(unittest.TestCase):
    def test_stop_zeroes_speed(self):
        bike = Bicycle()
        bike.pedal(effort=3.0)
        bike.stop()
        self.assertEqual(bike.speed_kmh, 0.0)
        self.assertFalse(bike.is_moving)


# ---------------------------------------------------------------------------
# String representations
# ---------------------------------------------------------------------------

class TestRepresentations(unittest.TestCase):
    def test_status_contains_brand(self):
        bike = Bicycle(brand="Specialized")
        self.assertIn("Specialized", bike.status())

    def test_repr_contains_brand(self):
        bike = Bicycle(brand="Cannondale")
        self.assertIn("Cannondale", repr(bike))

    def test_str_equals_status(self):
        bike = Bicycle()
        self.assertEqual(str(bike), bike.status())


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    unittest.main()

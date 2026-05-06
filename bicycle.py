"""
bicycle.py - A simple Bicycle class implementation.
"""


class Bicycle:
    """
    Represents a bicycle with common attributes and behaviours.

    Attributes:
        brand (str): The manufacturer's brand name.
        model (str): The model name of the bicycle.
        gear_count (int): Total number of gears available.
        wheel_size_inches (float): Diameter of the wheels in inches.
        color (str): Color of the bicycle frame.
        current_gear (int): The currently selected gear (1-indexed).
        speed_kmh (float): Current speed in kilometres per hour.
        is_moving (bool): Whether the bicycle is currently moving.
    """

    def __init__(
        self,
        brand: str = "Generic",
        model: str = "City Bike",
        gear_count: int = 21,
        wheel_size_inches: float = 26.0,
        color: str = "black",
    ) -> None:
        if gear_count < 1:
            raise ValueError("gear_count must be at least 1.")
        if wheel_size_inches <= 0:
            raise ValueError("wheel_size_inches must be positive.")

        self.brand = brand
        self.model = model
        self.gear_count = gear_count
        self.wheel_size_inches = wheel_size_inches
        self.color = color

        # Dynamic state
        self.current_gear: int = 1
        self.speed_kmh: float = 0.0
        self.is_moving: bool = False

    # ------------------------------------------------------------------
    # Gear controls
    # ------------------------------------------------------------------

    def shift_up(self) -> None:
        """Shift up one gear (towards higher gear numbers)."""
        if self.current_gear < self.gear_count:
            self.current_gear += 1
            print(f"Shifted up → gear {self.current_gear}/{self.gear_count}")
        else:
            print(f"Already in the highest gear ({self.gear_count}).")

    def shift_down(self) -> None:
        """Shift down one gear (towards lower gear numbers)."""
        if self.current_gear > 1:
            self.current_gear -= 1
            print(f"Shifted down → gear {self.current_gear}/{self.gear_count}")
        else:
            print("Already in the lowest gear (1).")

    # ------------------------------------------------------------------
    # Riding controls
    # ------------------------------------------------------------------

    def pedal(self, effort: float = 1.0) -> None:
        """
        Pedal the bicycle, increasing speed.

        Args:
            effort: A multiplier (> 0) representing how hard you pedal.
                    Higher gear + more effort → greater speed increase.
        """
        if effort <= 0:
            raise ValueError("effort must be greater than 0.")

        acceleration = effort * self.current_gear * 2.0  # km/h gained
        self.speed_kmh += acceleration
        self.is_moving = self.speed_kmh > 0
        print(
            f"Pedalling (effort={effort:.1f}) in gear {self.current_gear} "
            f"→ speed {self.speed_kmh:.1f} km/h"
        )

    def brake(self, force: float = 1.0) -> None:
        """
        Apply the brakes, reducing speed.

        Args:
            force: A multiplier (> 0) representing braking strength.
        """
        if force <= 0:
            raise ValueError("force must be greater than 0.")

        deceleration = force * 5.0  # km/h lost
        self.speed_kmh = max(0.0, self.speed_kmh - deceleration)
        self.is_moving = self.speed_kmh > 0
        print(f"Braking (force={force:.1f}) → speed {self.speed_kmh:.1f} km/h")

    def stop(self) -> None:
        """Bring the bicycle to a complete stop."""
        self.speed_kmh = 0.0
        self.is_moving = False
        print("Bicycle has stopped.")

    # ------------------------------------------------------------------
    # Information
    # ------------------------------------------------------------------

    def status(self) -> str:
        """Return a human-readable status summary."""
        motion = "moving" if self.is_moving else "stationary"
        return (
            f"{self.color.capitalize()} {self.brand} {self.model} | "
            f"Gear: {self.current_gear}/{self.gear_count} | "
            f"Speed: {self.speed_kmh:.1f} km/h | "
            f"Status: {motion}"
        )

    def __repr__(self) -> str:
        return (
            f"Bicycle(brand={self.brand!r}, model={self.model!r}, "
            f"gear_count={self.gear_count}, "
            f"wheel_size_inches={self.wheel_size_inches}, "
            f"color={self.color!r})"
        )

    def __str__(self) -> str:
        return self.status()


# ------------------------------------------------------------------
# Quick demo
# ------------------------------------------------------------------

if __name__ == "__main__":
    bike = Bicycle(brand="Trek", model="FX 3", gear_count=21, color="blue")

    print("=== Bicycle created ===")
    print(bike)
    print()

    print("=== Start riding ===")
    bike.pedal(effort=1.0)
    bike.pedal(effort=1.5)
    bike.shift_up()
    bike.pedal(effort=2.0)
    print()

    print("=== Braking ===")
    bike.brake(force=2.0)
    bike.shift_down()
    bike.stop()
    print()

    print("=== Final status ===")
    print(bike.status())

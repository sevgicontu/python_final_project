"""A sinusoidal centerline parameterized by distance travelled in metres."""
from math import atan, cos, degrees, hypot, sin

import numpy as np
from ursina import Vec3


class GardenPath:
    def __init__(self, length: float):
        self.length = float(length)
        self.clearings = []
        # Extend the lookup both ways for approach stones and distant vegetation.
        z = np.arange(-20., self.length + 40., .01)
        x = .76 * np.sin(.247 * z)
        arc = np.r_[0., np.cumsum(np.hypot(np.diff(z), np.diff(x)))]
        self._z = z
        self._arc = arc - arc[2000]

    def _depth(self, s):
        return float(np.interp(s, self._arc, self._z))

    def position(self, s: float, offset: float = 0) -> Vec3:
        """Positive offsets are to the walker's right."""
        z = self._depth(s)
        slope = .76 * .247 * cos(.247 * z)
        dx = offset / hypot(1, slope)
        return Vec3(.76 * sin(.247 * z) + dx, 0., z - slope * dx)

    def heading(self, s: float) -> float:
        return degrees(atan(.76 * .247 * cos(.247 * self._depth(s))))

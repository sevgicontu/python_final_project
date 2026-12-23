import math

import pytest

from garden.path import GardenPath


def test_path_arc_distance_and_offsets():
    path = GardenPath(40)
    origin = path.position(0)
    assert origin.x == pytest.approx(0, abs=1e-5)
    assert origin.z == pytest.approx(0, abs=1e-5)
    points = [path.position(i / 10) for i in range(101)]
    distance = sum(math.hypot(b.x - a.x, b.z - a.z) for a, b in zip(points, points[1:]))
    assert distance == pytest.approx(10, abs=.005)
    center, right = path.position(8), path.position(8, 2)
    assert math.hypot(right.x - center.x, right.z - center.z) == pytest.approx(2, abs=1e-5)
    assert right.x > center.x

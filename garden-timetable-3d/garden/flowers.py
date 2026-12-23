"""Seeded pointillist flower drifts built along the timetable's arc distances."""

from hashlib import blake2b
from math import ceil, pi

import numpy as np
from ursina import Entity

from garden.particles import make_points

_TAU = 2 * pi
_QUALITY = {"high": (1.0, 1.0), "medium": (.76, .66), "low": (.57, .39)}


def _color(points, tint, opacity, rng, shimmer=.22):
    count = len(points)
    rgba = np.empty((count, 4))
    rgba[:, :3] = np.asarray(tint) * rng.uniform(1 - shimmer, 1 + shimmer, (count, 1))
    rgba[:, 3] = opacity * rng.uniform(.76, 1., count)
    return np.column_stack((points, rgba))


def _frame(normal):
    normal = np.asarray(normal, dtype=float)
    normal /= np.linalg.norm(normal)
    reference = (0, 0, 1) if abs(normal[2]) < .85 else (1, 0, 0)
    first = np.cross(normal, reference)
    first /= np.linalg.norm(first)
    return first, np.cross(normal, first), normal


def _petal(head, frame, angle, length, width, rise, curl, count, rng):
    u = rng.uniform(.07, 1, count)
    v = rng.uniform(-1, 1, count)
    envelope = np.sin(pi * u ** 1.7) ** .62
    a, b, normal = frame
    radial = a * np.cos(angle) + b * np.sin(angle)
    cross = -a * np.sin(angle) + b * np.cos(angle)
    ribs = (.6 + .4 * np.cos(25 * v + 5 * u))
    radial_distance = length * (.12 + .91 * u - curl * .13 * u ** 7)
    transverse = width * (v * envelope + .10 * np.sin(6 * u))
    depth = length * (rise * u ** 1.4 - curl * .36 * u ** 6
                      + .18 * (v * envelope) ** 2 + .012 * ribs)
    points = (head + radial_distance[:, None] * radial
              + transverse[:, None] * cross + depth[:, None] * normal)
    return points, u, v


def _radial(bloom, head, normal, radius, tint, species, detail, rng):
    frame = _frame(normal)
    rotation = rng.uniform(0, _TAU)
    if species == "dahlia":
        rings = ((13, 1., .19, -.21, .45), (11, .78, .20, .07, .3),
                 (9, .58, .21, .39, .12), (7, .36, .19, .81, .09),
                 (5, .23, .20, .98, .02))
    elif species == "iris":
        rings = ((3, 1.16, .34, -.45, .47), (3, .73, .39, .73, .17))
    else:
        rings = ((8, 1., .31, .13, .25), (8, .90, .28, .04, .55))
    for ring, (petal_count, scale, width, rise, curl) in enumerate(rings):
        for index in range(petal_count):
            angle = rotation + _TAU * (index + ring * .48) / petal_count
            points, u, v = _petal(
                head, frame, angle, radius * scale * rng.uniform(.88, 1.12),
                radius * scale * width, rise, curl,
                max(12, int(detail * (66 if species == "dahlia" else 126))), rng)
            edge = np.clip(u ** 3 * .54 + np.abs(v) ** 6 * .18, 0, .67)
            base = np.asarray(tint) * (.40 + .60 * u[:, None])
            pearlescent = np.minimum(1, .61 + .65 * np.asarray(tint))
            palette = base * (1 - edge[:, None]) + pearlescent * edge[:, None]
            bloom.append(_color(points, palette, (.69 if ring == 0 else .52), rng))
    a, b, n = frame
    count = int(170 * detail)
    theta = np.arange(count) * 2.39996
    distance = (.24 if species == "cosmos" else .16) * radius * np.sqrt(
        (np.arange(count) + .5) / count)
    crown = (head + (distance * np.cos(theta))[:, None] * a
             + (distance * np.sin(theta))[:, None] * b
             + radius * rng.uniform(.06, .16, (count, 1)) * n)
    bloom.append(_color(crown, (1., .81, .36), .94, rng))


def _bells(bloom, stalk, height, radius, tint, detail, rng):
    rotation = rng.uniform(0, _TAU)
    for index in range(7):
        step = index / 7
        angle = rotation + index * 2.399963
        out = np.array((np.cos(angle), 0., np.sin(angle)))
        a, b, normal = _frame(out * (1 - .25 * step) + (0, -.38 + step * .72, 0))
        head = stalk + (0, height * (.44 + .61 * step), 0) + out * radius * .31
        length = radius * (1.12 - .64 * step) * rng.uniform(.86, 1.13)
        count = int(detail * 475)
        t = rng.uniform(0, 1, count)
        theta = rng.uniform(0, _TAU, count)
        frill = t ** 6 * .17 * np.cos(5 * theta)
        flare = length * ((.20 + .20 * np.sin(pi * t) + .34 * t ** 3) + frill)
        points = (head + (length * (t + frill * .3))[:, None] * normal
                  + (flare * np.cos(theta))[:, None] * a
                  + (flare * np.sin(theta))[:, None] * b)
        pearl = np.minimum(1, .59 + np.asarray(tint) * .64)
        brightness = t[:, None] ** 7
        palette = tint * (.54 + .40 * t[:, None]) * (1 - brightness) + pearl * brightness
        bloom.append(_color(points, palette, .89, rng, shimmer=.14))
        throat_theta = rng.uniform(0, _TAU, count // 9)
        throat_dist = rng.uniform(.09, .30, count // 9) * length
        interior = (head + length * .80 * normal
                    + (throat_dist * np.cos(throat_theta))[:, None] * a
                    + (throat_dist * np.sin(throat_theta))[:, None] * b)
        bloom.append(_color(interior, (1., .86, .62), .78, rng))


def _foliage(leaves, base, upper, height, detail, rng):
    delta = upper - base
    t = np.linspace(0, 1, int(168 * detail))
    stalk = base + t[:, None] * delta + rng.normal(0, .006, (len(t), 3))
    leaves.append(_color(stalk, (.14, .42, .26), .67, rng))
    spin = rng.uniform(0, _TAU)
    for i in range(6):
        azimuth = spin + i * 2.39996
        fraction = .09 + .067 * i
        origin = base + delta * fraction
        length = rng.uniform(.22, .37) * (.71 + .30 * height) * (1 - .38 * fraction)
        out = np.array((np.cos(azimuth), 0, np.sin(azimuth)))
        left = np.array((-out[2], 0, out[0]))
        count = int(149 * detail)
        u = rng.uniform(0, 1, count)
        v = rng.uniform(-1, 1, count)
        taper = (np.sin(pi * u) ** .86) * (.95 + .05 * np.cos(63 * u))
        width = length * .24 * v * taper
        lift = length * (.88 * u - .68 * u ** 2 - .21 * v ** 2 * taper)
        points = origin + length * u[:, None] * out + width[:, None] * left
        points[:, 1] += lift
        veins = (np.abs(v) < .055) | (np.abs(np.sin(27 * u - 3 * np.abs(v))) < .085)
        palette = np.where(veins[:, None], (.24, .53, .32), (.071, .262, .176))
        leaves.append(_color(points, palette, .74, rng))


class FlowerBed:
    def __init__(self, root, patches, blooms):
        self.root = root
        self._patches = patches
        self._blooms = blooms
        self.gain = 1.
        self.set_selected(False)

    def set_selected(self, selected):
        strength = self.gain * (1.43 if selected else 1.)
        for bloom in self._blooms:
            bloom.setColorScale(strength, strength, strength, 1.)

    def update(self, time):
        for patch, phase in self._patches:
            patch.rotation_z = .88 * np.sin(time * 1.21 + phase)
            patch.rotation_x = .58 * np.sin(time * .79 + phase)


def build_bed(parent, path, bed, quality="High"):
    """Build a repeatable bed whose plant bases follow the course's path span."""
    density, detail = _QUALITY.get(str(quality).lower(), _QUALITY["high"])
    key = f"{bed.course.id}/{bed.start}/{bed.end}/{bed.side}/{bed.lane}"
    rng = np.random.default_rng(int.from_bytes(blake2b(key.encode(), digest_size=8).digest(), "little"))
    span = float(bed.end - bed.start)
    root = Entity(parent=parent, name=f"{bed.course.id} flowers")
    patches = []
    blooms = []
    if span <= 0:
        return FlowerBed(root, patches, blooms)

    species = bed.course.species.strip().lower()
    if species not in ("foxglove", "cosmos", "dahlia", "iris"):
        species = "cosmos"
    tint = np.asarray(bed.course.color, dtype=float)[:3] / 255.
    tint = .08 + .92 * np.clip(tint, 0, 1)
    # Split long drifts so sway pivots stay close to the plants and distant
    # chunks can be frustum culled without affecting the rest of the bed.
    patch_count = max(1, ceil(span / 2.5))
    for i in range(patch_count):
        start = float(bed.start) + span * i / patch_count
        end = float(bed.start) + span * (i + 1) / patch_count
        middle = (start + end) / 2
        offset = 1.24 + bed.lane * 1.37
        anchor = path.position(middle, bed.side * offset)
        patch = Entity(parent=root, position=anchor)
        patches.append((patch, rng.uniform(0, _TAU)))
        bloom, foliage = [], []
        count = max(3, ceil((end - start) * (4.6 if species=="foxglove" else 6.4) * density))
        for plant in range(count):
            s = start + (plant + rng.uniform(.12, .88)) * (end - start) / count
            sideways = offset + (plant % 3) * .39 + rng.uniform(-.11, .15)
            position = path.position(s, bed.side * sideways) - anchor
            base = np.array((position.x, position.y + .025, position.z))
            foreground = plant % 3 == 0
            tall = plant % 5 in (1, 4)
            radius = rng.uniform(.16, .26) if species != "foxglove" else rng.uniform(.152, .217)
            radius *= 1.18 if foreground else 1.03
            height = (rng.uniform(1.13, 1.63) if tall else rng.uniform(.74, 1.19)) + min(.55, .32 * bed.lane)
            lean = rng.uniform(-.13, .13, 2)
            top = base + (lean[0], height, lean[1])
            plant_tint = np.clip(tint + rng.uniform(-.12, .12, 3), .08, 1.)
            _foliage(foliage, base, top, height, detail, rng)
            if species == "foxglove":
                _bells(bloom, base + (lean[0] * .55, 0, lean[1] * .55),
                       height, radius, plant_tint, detail, rng)
            else:
                facing = np.array((rng.uniform(-.75, .75), rng.uniform(.25, .92),
                                   rng.uniform(-.96, -.22)))
                _radial(bloom, top, facing, radius, plant_tint, species, detail, rng)
        make_points(patch, "stems and veined leaves", foliage, 2.1)
        # Sparse outer pass gives the petal edges a diffused luminous fringe.
        glow = np.concatenate(bloom)[::18].copy()
        glow[:, 6] *= .085
        blooms.append(make_points(patch, 'petal halo', [glow], 12., luminous=True))
        blooms.append(make_points(patch, "flower petals and pollen", bloom, 3.6 if species == "foxglove" else 2.6,
                                  luminous=True))
    return FlowerBed(root, patches, blooms)

"""Coarse flower-bed picking without one collider per flower."""

from ursina import Entity, Vec3, raycast, camera, mouse


class BedSelection:
    def __init__(self, parent, path, bed, flowers):
        self.bed = bed
        self.flowers = flowers
        self.areas = []
        # Short oriented boxes follow the curve. Their faces never enter the trail.
        length = bed.end - bed.start
        segments = max(1, int(length / 1.15) + 1)
        step = length / segments
        for index in range(segments):
            distance = bed.start + (index + .5) * step
            center = path.position(distance, bed.side * (1.64 + bed.lane * 1.37))
            area = Entity(parent=parent, model='cube', visible=False, collider='box',
                          position=center + Vec3(0, .97 + min(.55, .32*bed.lane), 0),
                          rotation_y=path.heading(distance), scale=(1.34, 1.94, step + .08))
            area.bed_selection = self
            area.course = bed.course
            self.areas.append(area)


def pick_course(root):
    """Cast the cursor ray against group volumes only."""
    from panda3d.core import Point2
    return pick_course_at(root, Point2(2 * mouse.x / camera.aspect_ratio, 2 * mouse.y))


def pick_course_at(root, screen_point):
    """Cast from a normalized Panda3D lens coordinate."""
    from panda3d.core import Point3

    near, far = Point3(), Point3()
    if not camera.lens.extrude(screen_point, near, far):
        return None
    from ursina import scene
    origin = Vec3(scene.get_relative_point(camera, near))
    end = Vec3(scene.get_relative_point(camera, far))
    hit = raycast(origin, (end - origin).normalized(), distance=55, traverse_target=root)
    return hit.entity if hit.hit else None

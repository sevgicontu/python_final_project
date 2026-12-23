"""First-person walking constrained to the garden path."""

from math import exp

from ursina import camera, held_keys, mouse


def approach(value, target, response, dt):
    """Ease towards a target independently of the frame rate."""
    return target + (value - target) * exp(-response * dt)


class Walker:
    def __init__(self, path):
        self.path = path
        self.distance = self.target = 0.0
        self.yaw = self.pitch = 0.0
        self.look_yaw = self.look_pitch = 0.0
        self.heading = path.heading(0)
        self.place()

    def jump(self, distance):
        self.target = self.distance = max(0., min(distance, self.path.length - .35))
        self.heading = self.path.heading(self.distance)
        self.yaw = self.pitch = self.look_yaw = self.look_pitch = 0.
        self.place()

    def walk(self, distance):
        self.target = min(self.path.length - 0.35, max(0, self.target + distance))

    def place(self):
        camera.position = self.path.position(self.distance)
        camera.y += 1.60
        camera.rotation = (8 + self.pitch, self.heading + self.yaw, 0)

    def update(self, dt, allow_input=True):
        if allow_input:
            forward = bool(held_keys['w'] or held_keys['up arrow'])
            back = bool(held_keys['s'] or held_keys['down arrow'])
            self.walk((forward - back) * 3.1 * dt)
            if held_keys['right mouse']:
                self.look_yaw = min(70, max(-70, self.look_yaw + mouse.velocity.x * 200))
                self.look_pitch = min(26, max(-36, self.look_pitch - mouse.velocity.y * 170))
        self.distance = approach(self.distance, self.target, 5.5, dt)
        if abs(self.target - self.distance) < .0001:
            self.distance = self.target
        self.heading = approach(self.heading, self.path.heading(self.distance), 4.5, dt)
        self.yaw = approach(self.yaw, self.look_yaw, 9, dt)
        self.pitch = approach(self.pitch, self.look_pitch, 9, dt)
        self.place()

from miniworlds import Actor


class Player(Actor):
    """Spielerfigur, gesteuert mit W, A, S und D."""

    def on_setup(self):
        self.size = (24, 24)
        self.fill_color = (80, 200, 255)
        self.collision_group = "player"
        self.collision_type = "rect"
        self.speed = 4
        self.layer = 3

    def on_key_pressed_w(self):
        self._move(0, -self.speed)

    def on_key_pressed_s(self):
        self._move(0, self.speed)

    def on_key_pressed_a(self):
        self._move(-self.speed, 0)

    def on_key_pressed_d(self):
        self._move(self.speed, 0)

    def _move(self, dx, dy):
        x, y = self.center
        margin = 12
        self.center = (
            min(self.world.width - margin, max(margin, x + dx)),
            min(self.world.height - margin, max(margin, y + dy)),
        )

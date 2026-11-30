import miniworlds as mw
from miniworlds import Actor, Text
from classes.Bullet import Bullet


class Plane(Actor):
    def on_setup(self):
        self.add_costume("planered1")
        self.gravity = 0.1
        self.velocity_y = 0
        self.fire = False

    def act(self):
        self.velocity_y += self.gravity
        self.velocity_y *= 0.9  # friction
        self.y += self.velocity_y
        if self.y >= self.world.ground_level:
            self.y = self.world.ground_level
            self.velocity_y = 0
        if self.y <= 20:
            self.y = 20
            self.velocity_y = 0

    def on_key_down_w(self):
        self.velocity_y -= 5

    def on_key_down_d(self):
        if not self.fire:
            self.fire = True
            bullet = Bullet()

            @mw.timer(frames=30)
            def downtime():
                self.fire = False

    def on_detecting_enemy(self, other):
        text = Text((self.world.width / 2, self.world.height / 2), "GAME OVER")
        text.color = (0, 0, 0)
        self.world.stop()

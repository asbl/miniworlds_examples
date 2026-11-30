import miniworlds as mw
from miniworlds import Actor


class Bullet(Actor):
    def on_setup(self):
        self.add_costume("laserred")
        self.x = self.world.plane.x
        self.y = self.world.plane.y
        self.speed = 25

    def act(self):
        self.x += self.speed

    def on_detecting_enemy(self, enemy):
        enemy.reset()
        self.remove()

    def on_not_detecting_world(self):
        self.remove()

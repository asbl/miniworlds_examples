import miniworlds as mw
from miniworlds import Actor
from random import randint, choice


class Enemy(Actor):

    enemy_ships = ["shipbeige", "shipblue", "shipgreen", "shippink", "shipyellow"]

    def on_setup(self):
        self.add_costume(choice(self.enemy_ships))
        self.speed = -1.5

    def reset(self):
        self.x = randint(self.world.width + 50, self.world.width + 500)
        self.y = randint(25, self.world.ground_level)

    def act(self):
        self.x += self.speed
        if self.x <= -self.world.width:
            self.reset()

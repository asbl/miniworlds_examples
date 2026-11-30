import miniworlds as mw
from miniworlds import Actor
import random


class Asteroid(Actor):
    def __init__(self, position):
        super().__init__(position)
        self.add_costume("images/asteroid.png")
        self.size = (30, 30)
        self.direction = random.randint(0, 360)

    def act(self):
        borders = self.detect_borders()
        if borders:
            self.bounce_from_border(borders)
        self.move()

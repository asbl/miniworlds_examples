import miniworlds as mw
from miniworlds import World
from classes.Asteroid import Asteroid
from classes.Player import Player
import random


class MyWorld(World):

    def on_setup(self):
        asteroids = list()
        for i in range(5):
            asteroid = Asteroid(
                position=(
                    random.randint(30, self.width - 30),
                    random.randint(0 + 30, self.height - 30),
                )
            )
            asteroids.append(asteroid)
        Player(position=(40, 40))
        self.add_background("images/galaxy.jpg")
        self.score = mw.Number((20, 20))
        self.score.size = (100, 50)

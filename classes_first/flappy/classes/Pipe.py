import miniworlds as mw
from miniworlds import Actor
import random


class Pipe(Actor):

    def on_setup(self):
        self.add_costume("images/pipe1.png")
        self.costume.is_rotatable = False
        self.size = (80, 300)
        self.passed = False
        self.set_simulation("manual")
        self.set_velocity_x(-150)
        self.origin = "topleft"

    def top(self):
        self.costume.orientation = -180

    def act(self):
        if self.position[0] < 75 and self.passed is False:
            self.passed = True
            self.world.score.inc()

    def on_detecting_left_border(self):
        self.move_to((random.randint(750, 800), self.y))
        self.set_velocity_x(-150)
        self.passed = False

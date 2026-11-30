import miniworlds as mw
from miniworlds import Rectangle


class Paddle(Rectangle):
    def on_setup(self):
        self.size = (10, 80)
        self.costume.is_rotatable = False
        self.physics.simulation = "manual"
        self.physics.friction = 0
        self.physics.elasticity = 1

import miniworlds as mw
from miniworlds import Actor


class Plattform(Actor):

    def on_setup(self):
        self.add_costume("images/stone.png")
        self.size = (256, 64)
        self.costume.is_textured = True
        self.direction = 0
        self.physics.simulation = "manual"
        self.physics.friction = 2
        self.static = True

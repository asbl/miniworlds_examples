import miniworlds as mw
from miniworlds import Line


class Border(Line):

    def on_setup(self):
        self.physics.friction = 0
        self.physics.elasticity = 1
        self.physics.simulation = "manual"

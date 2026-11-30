import miniworlds as mw
from miniworlds import Circle


class Marble(Circle):
    def on_setup(self):
        self.color = (80, 160, 180)
        self.physics.elasticity = 0.2

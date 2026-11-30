import miniworlds as mw
from miniworlds import Actor


class Cloud(Actor):
    def __init__(self, position):
        super().__init__(position)

    def on_setup(self):
        self.size = 40
        self.physics.simulation = "manual"
        self.add_costume("images/cloud.png")
        self.costume.is_scaled = True
        self.center = self.position

    def on_touching_actor(self, other, info):
        other.impulse(0, 1500)

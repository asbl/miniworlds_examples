import miniworlds as mw
from miniworlds import Actor


class Trap(Actor):

    def __init__(self, position, trap):
        super().__init__(position)
        self.trap = trap
        self.size = 10
        self.color = (0, 0, 0)

    def on_setup(self):
        self.physics.simulation = None

    def on_detecting_actor(self, other):
        self.remove()
        self.trap.remove()

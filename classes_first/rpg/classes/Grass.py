import miniworlds as mw
from miniworlds import Actor


class Grass(Actor):

    def on_setup(self):
        self.add_costume("images/grass.png")
        self.static = True

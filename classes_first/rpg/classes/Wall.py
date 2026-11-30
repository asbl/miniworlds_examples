import miniworlds as mw
from miniworlds import Actor


class Wall(Actor):

    def on_setup(self):
        self.add_costume("images/wall.png")
        self.static = True
        self.is_blocking = True

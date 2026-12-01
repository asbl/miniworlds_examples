import miniworlds as mw
from miniworlds import Actor


class Key(Actor):
    def on_setup(self):
        self.add_costume("images/key.png")
        self.layer = 1

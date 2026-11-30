import miniworlds as mw
from miniworlds import Actor


class Key(Actor):
    def on_setup(self):
        self.add_costume("key")
        self.layer = 1

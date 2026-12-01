import miniworlds as mw
from miniworlds import Actor


class Door(Actor):
    def on_setup(self):
        self.add_costume("images/door_closed.png")
        self.add_costume("images/door_open.png")
        self.switch_costume(0)
        self.open = False

    def open_door(self):
        self.open = True
        self.switch_costume(1)

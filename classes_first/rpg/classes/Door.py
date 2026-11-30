import miniworlds as mw
from miniworlds import Actor


class Door(Actor):

    def on_setup(self):
        self.add_costume("images/door_closed.png")
        self.costume_open = self.add_costume("images/door_open.png")
        self.closed = True

    def open(self):
        if self.closed:
            self.switch_costume(self.costume_open)
            #self.world.play_sound("sounds/olddoor.wav")
            self.closed = False

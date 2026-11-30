import miniworlds as mw
from miniworlds import Actor


class Fireplace(Actor):

    def on_setup(self):
        self.add_costume("images/fireplace_0.png")
        self.costume_burned = self.add_costume(["images/fireplace_1.png", "images/fireplace_2.png"])
        self.burning = False

    def burn(self):
        if not self.burning:
            self.burning = True
            self.world.play_sound("sounds/fireplace.wav")
            self.switch_costume(self.costume_burned)
            self.costume.is_animated = True

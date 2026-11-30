import miniworlds as mw
from miniworlds import Actor


class Torch(Actor):

    def on_setup(self):
        self.add_costume("images/torch.png")

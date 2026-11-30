import miniworlds as mw
from miniworlds import CounterLabel


class SelectorLabel(CounterLabel):
    def __init__(self, name):
        super().__init__(name)
        self.object = None
        self.color = (100,100,100)
        self.text.color = (180, 180, 180)

    def on_clicked_left(self, mouse_pos):
        for actor in self.world.actors:
            if isinstance(actor, SelectorLabel):
                actor.color = (100,100, 100)
                actor.text.color = (255, 255, 255)
        self.object.world.select_object(self.object)
        self.color = (0,100,200)
        self.text.color = (255, 255, 255)

import miniworlds as mw
from classes.ObjectFactory import ObjectFactory
from classes.Cloud import Cloud


class CloudFactory(ObjectFactory):

    def __init__(self, world, max_length):
        super().__init__(world, "Cloud")
        self.max_length = max_length
        self.needs_two_clicks = False

    def create_actor(self, saved_mouse_pos, mouse_pos):
        t = Cloud(mouse_pos)
        return t

    def create_object(self, saved_mouse_pos, mouse_pos):
        return super().create_object(saved_mouse_pos, mouse_pos)

    def valid_placement(self, mouse_pos):
        return self.selector_label.get_value() > 0

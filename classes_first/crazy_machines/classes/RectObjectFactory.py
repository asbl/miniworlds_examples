import miniworlds as mw
from classes.ObjectFactory import ObjectFactory


class RectObjectFactory(ObjectFactory):

    def __init__(self, world, max_length):
        super().__init__(world, "Rectangle")
        self.max_length = max_length

    def create_actor(self, saved_mouse_pos, mouse_pos):
        rect = mw.Rectangle(
            self.saved_mouse_pos, mouse_pos[0] - self.saved_mouse_pos[0], mouse_pos[1] - self.saved_mouse_pos[1], origin = "topleft"
        )
        # Placed objects are the fixtures of the machine: keep them in place.
        rect.physics.simulation = None
        return rect

    def valid_placement(self, mouse_pos):
        return (
            self.saved_mouse_pos
            and self.world.distance_to(self.saved_mouse_pos, mouse_pos) < self.max_length
            and self.selector_label.get_value() > 0
            and mouse_pos[0] - self.saved_mouse_pos[0] > 0
            and mouse_pos[1] - self.saved_mouse_pos[1] > 0
        )

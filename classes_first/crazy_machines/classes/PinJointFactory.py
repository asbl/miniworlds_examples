import miniworlds as mw
from classes.ObjectFactory import ObjectFactory


class PinJointFactory(ObjectFactory):

    def __init__(self, world, max_length, anchor):
        super().__init__(world, "Linked circle")
        self.max_length = max_length
        self.anchor = anchor
        self.needs_two_clicks = False

    def create_actor(self, saved_mouse_pos, mouse_pos):
        c = mw.Circle(mouse_pos, 10)
        return c

    def create_object(self, saved_mouse_pos, mouse_pos):
        c = super().create_object(saved_mouse_pos, mouse_pos)
        c.physics.join(self.anchor)
        self.world.connect(c, self.anchor)

    def valid_placement(self, mouse_pos):
        distance = self.world.distance_to(mouse_pos, self.anchor.position)
        return bool(distance) and distance < 100 and self.selector_label.get_value() > 0

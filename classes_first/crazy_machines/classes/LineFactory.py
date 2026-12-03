import miniworlds as mw
from classes.ObjectFactory import ObjectFactory


class LineFactory(ObjectFactory):

    def __init__(self, world, max_length):
        super().__init__(world, "Line")
        self.max_length = max_length

    def valid_placement(self, mouse_pos):
        return (
            self.saved_mouse_pos
            and self.world.distance_to(mouse_pos, self.saved_mouse_pos) < self.max_length
            and self.selector_label.get_value() > 0
        )

    def create_actor(self, saved_mouse_pos, mouse_pos):
        # Placed lines are the ramps of the machine: they stay where they were
        # drawn instead of falling with the physics simulation.
        line = mw.Line(self.saved_mouse_pos, mouse_pos)
        line.physics.simulation = None
        return line

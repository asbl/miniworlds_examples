import miniworlds as mw
from classes.SelectorLabel import SelectorLabel


class ObjectFactory:
    def __init__(self, world, name):
        self.saved_mouse_pos = None
        """ObjectFactory.saved_mouse_pos saved coordinates"""
        self.name = name
        self.selector_label = SelectorLabel(name)
        self.selector_label.set(1)
        self.max_objects = 1
        self.world = world
        self.dummy = None
        self.needs_two_clicks = True

    def on_down(self, mouse_pos):
        if (
            self.needs_two_clicks
            and not self.saved_mouse_pos
            and self.world.camera.is_in_screen(mouse_pos)
            and self.selector_label.get_value() > 0
        ):
            # Save mouse pos
            self.saved_mouse_pos = mouse_pos
        elif (
            self.needs_two_clicks
            and self.valid_placement(mouse_pos)
            and self.world.camera.is_in_screen(mouse_pos)
        ):
            # Create object with two clicks
            self.create_object(self.saved_mouse_pos, mouse_pos)
            self.selector_label.sub(1)
        elif (
            not self.needs_two_clicks
            and self.valid_placement(mouse_pos)
            and self.world.camera.is_in_screen(mouse_pos)
        ):
            # Create object with one click
            self.saved_mouse_pos = mouse_pos
            self.create_object(self.saved_mouse_pos, mouse_pos)
            self.selector_label.sub(1)
        else:
            pass

    def create_dummy(self, saved_mouse_pos, mouse_pos):
        obj = self.create_actor(saved_mouse_pos, mouse_pos)
        obj.border_color = (200, 200, 200, 150)
        obj.color = (200, 200, 200, 150)
        obj.physics.simulation = None
        return obj

    def create_object(self, saved_mouse_pos, mouse_pos):
        if self.dummy:
            self.dummy.remove()
        actor = self.create_actor(saved_mouse_pos, mouse_pos)
        self.saved_mouse_pos = None
        return actor

    def valid_placement(self, mouse_pos):
        del mouse_pos
        return False

    def add_to_level(self, max_objects):
        self.selector_label.world = self.world.toolbar
        self.world.objects.append(self)
        self.max_objects = max_objects
        self.selector_label.set(self.max_objects)
        self.selector_label.object = self

    def on_motion(self, mouse_pos):
        if self.dummy:
            self.dummy.remove()
        if self.needs_two_clicks and self.saved_mouse_pos and self.valid_placement(mouse_pos):
            self.dummy = self.create_dummy(self.saved_mouse_pos, mouse_pos)
        elif not self.needs_two_clicks and self.valid_placement(mouse_pos):
            self.dummy = self.create_dummy(self.saved_mouse_pos, mouse_pos)

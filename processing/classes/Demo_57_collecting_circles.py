import miniworlds as mw

import random

class Demo_57_collecting_circles(mw.World):
    def on_setup(self):
        self.size = (400, 200)
        self.points = mw.Number.from_topleft((0,0), 0)
        self.red_circles = []
        self.green_circles = []

    def act(self):
        if self.frame % 100 == 0:
            c = mw.Circle((400, random.randint(0,200)), 40)
            c.color = (255, 0, 0)
            self.red_circles.append(c)
        elif self.frame % 50 == 0:
            c = mw.Circle((400, random.randint(0,200)), 40)
            c.color = (0, 255, 0)
            self.green_circles.append(c)
        for circle in self.red_circles:
            circle.move(direction = "left")
        for circle in self.green_circles:
            circle.move(direction = "left")

    def on_mouse_left(self, mouse_position):
        actors = self.get_actors_from_pixel(mouse_position)
        for actor in actors:
            if actor in self.red_circles:
                self.red_circles.remove(actor)
                actor.remove()
                self.points.set_number(self.points.get_number() - 1)
            elif actor in self.green_circles:
                self.green_circles.remove(actor)
                actor.remove()
                self.points.set_number(self.points.get_number() + 1)

import miniworlds as mw
from miniworlds import World, Actor
from classes.Plane import Plane
from classes.Enemy import Enemy


class RedBaronWorld(World):
    def on_setup(self):
        self.size = (800, 480)
        bottom_ground = self.height - 35
        nr_enemies = 10

        # Add backgrounds
        back0 = Actor(origin="topleft")
        back0.add_costume("background")
        back0.size = self.width, self.height
        back1 = Actor((self.width, 0), origin="topleft")
        back1.size = self.width, self.height
        back1.add_costume("background")
        self.backs = [back0, back1]

        ground0 = Actor((0, bottom_ground), origin="topleft")
        ground0.add_costume("groundgrass")
        ground0.width = self.width
        ground0.costume.is_scaled = True
        ground1 = Actor((self.width, bottom_ground), origin="topleft")
        ground1.add_costume("groundgrass")
        ground1.width = self.width
        ground1.costume.is_scaled = True
        self.grounds = [ground0, ground1]
        self.ground_level = self.height - 85
        self.plane = Plane((100, self.height / 2))

        for _ in range(nr_enemies):
            Enemy().reset()

    def act(self):
        for back in self.backs:
            back.x -= 1
            if back.x <= -self.width:
                back.x = self.width
        for ground in self.grounds:
            ground.x -= 2
            if ground.x <= -self.width:
                ground.x = self.width
                
    def on_key_down_space(self):
        if not self.is_running:
            self.reset()
            self.run()

import miniworlds as mw
from miniworlds_physics import PhysicsWorld as World


class Level1(World):
    def on_setup(self):
        self.size = (400, 400)
        self.add_background((205, 228, 250, 255))
        self.camera.world_size = (1200, 400)
        self.debug = False

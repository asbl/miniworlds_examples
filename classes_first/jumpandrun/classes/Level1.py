import miniworlds as mw
from miniworlds_physics import PhysicsWorld as World


class Level1(World):
    def on_setup(self):
        self.size = (400,400)
        self.camera.world_size = (1200, 400)
        self.debug = False

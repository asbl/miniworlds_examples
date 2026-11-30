import miniworlds as mw
from miniworlds_physics import PhysicsWorld as World
from classes.Bird import Bird
from classes.Pipe import Pipe


class MyWorld(World):

    def on_setup(self):
        self.add_background("images/background.png")
        bird = Bird((75, 200))
        self.pipe1 = Pipe()
        self.pipe1.topleft = (260, self.height - 280)
        self.pipe2 = Pipe(position=(520, 0))
        self.pipe2.top()
        self.pipe3 = Pipe(position=(780, self.height - 280))
        self.pipe4 = Pipe(position=(760, -100))
        self.pipe4.top()
        self.score = mw.Number(position=(10, 10))
        self.score.size = (40, 40)
        self.score.physics.simulation = None
        self.is_running = False

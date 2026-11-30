import miniworlds as mw
from miniworlds import Actor
from classes.Explosion import Explosion


class Laser(Actor):

    def on_setup(self):
        self.add_costume("images/laser.png")
        self.size = (30, 30)
        self.costume.is_upscaled = True
        self.costume.orientation = 180
        self.speed = 15
        self.world.sound.play("sounds/laser.wav")

    def act(self):
        self.move()

    def on_detecting_asteroid(self, other):
        other.remove()
        explosion = Explosion(position=(other.position[0] + 40, other.position[1] + 40))
        explosion.costume.is_animated = True
        self.world.score.set_value(self.world.score.get_value() + 100)
        self.world.sound.play("sounds/explosion.wav")
        self.remove()

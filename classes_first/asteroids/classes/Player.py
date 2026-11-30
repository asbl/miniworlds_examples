import miniworlds as mw
from miniworlds import Actor
from classes.Laser import Laser
from classes.Explosion import Explosion


class Player(Actor):

    def __init__(self, position):
        super().__init__(position)
        self.add_costume("images/ship.png")
        self.size = (30, 30)
        self.costume.orientation = -90

    def on_key_pressed_w(self):
        self.turn_left(10)

    def on_key_pressed_s(self):
        self.turn_right(10)

    def on_key_down_space(self):
        self.shoot()

    def act(self):
        self.move()

    def on_detecting_asteroid(self, asteroid):
        explosion = Explosion(position=(self.position[0] + 40, self.position[1] + 40))
        explosion.costume.is_animated = True
        self.world.sound.play("sounds/explosion.wav")
        self.remove()

    def on_detecting_borders(self, borders):
        self.bounce_from_border(borders)

    def shoot(self):
        laser = Laser.from_center(self.center)
        laser.direction = self.direction

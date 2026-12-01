import miniworlds as mw
from miniworlds import Actor
from classes.Wall import Wall


class Player(Actor):
    def on_setup(self):
        self.add_costume("images/player.png")
        self.layer = 1
        self.has_key = False

    def on_key_down_up(self):
        self.go("up")

    def on_key_down_down(self):
        self.go("down")

    def on_key_down_left(self):
        self.go("left")

    def on_key_down_right(self):
        self.go("right")

    def go(self, direction):
        self.move_in_direction(direction)
        if self.detect(Wall):
            self.undo_move()

    def on_detecting_key(self, other):
        self.has_key = True
        other.remove()

    def on_detecting_door(self, other):
        if other.open:
            return
        if not self.has_key:
            self.undo_move()
            return
        other.open_door()
        mw.Text((4, 4), "You won!")
        self.world.stop()

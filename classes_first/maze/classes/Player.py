import miniworlds as mw
from miniworlds import Actor
from classes.Wall import Wall


class Player(Actor):
    def on_setup(self):
        self.add_costume("player")
        self.layer = 1
        self.has_key = False

    def on_key_down(self, keys):
        if "UP" in keys:
            self.y -= 1
        elif "DOWN" in keys:
            self.y += 1
        elif "LEFT" in keys:
            self.x -= 1
        elif "RIGHT" in keys:
            self.x += 1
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

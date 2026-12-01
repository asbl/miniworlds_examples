import miniworlds as mw
from miniworlds import Actor
from classes.Wall import Wall
from classes.Player import Player


class Enemy(Actor):
    def on_setup(self):
        self.add_costume("images/enemy.png")
        self.velocity = 1
        self.layer = 1
        
    def act(self):
        self.move(self.velocity)
        if self.detect(Wall):
            self.undo_move()
            self.velocity = - self.velocity
            self.move(self.velocity)
        if self.detect(Player):
            mw.Text((4, 4), "Game Over")
            self.world.stop()

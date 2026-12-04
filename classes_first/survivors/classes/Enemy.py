from miniworlds import Actor

from classes.Player import Player


class Enemy(Actor):
    """Gegner, der in Denk-Schritten das Spieler-Ziel sucht und darauf zuläuft."""

    def on_setup(self):
        self.size = (28, 28)
        self.fill_color = (200, 60, 60)
        self.collision_group = "enemy"
        self.collision_type = "rect"
        self.health = 30
        self.speed = 1.5
        self.think_interval = 6
        self.layer = 2

    def on_think(self):
        self.target = self.world.find_nearest(self, collision_group="player")

    def act(self):
        target = getattr(self, "target", None)
        if target is not None and target.active:
            self.move_towards_fast(target, self.speed)
        if self.detect(Player):
            self.world.game_over()

    def hit(self, damage):
        self.health -= damage
        if self.health <= 0:
            self.world.register_kill(self)
            self.remove()

from miniworlds import Actor


class Projectile(Actor):
    """Gepooltes Projektil, das sein Ziel verfolgt und Gegner der Gruppe 'enemy' trifft."""

    def on_setup(self):
        self.size = (8, 8)
        self.fill_color = (255, 220, 80)
        self.collision_type = "rect"
        self.collision_targets = {"enemy"}
        self.collision_worldwide = True
        self.layer = 2

    def act(self):
        self.lifetime -= 1
        if self.lifetime <= 0:
            self.world.projectiles.release(self)
            return
        self.move_towards_fast(self.target, 8)
        for enemy in self.detect_all():
            enemy.hit(self.damage)
            self.world.projectiles.release(self)
            return

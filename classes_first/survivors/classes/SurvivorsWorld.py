import random

import miniworlds as mw
from miniworlds import ActorPool, Text, World

from classes.Enemy import Enemy
from classes.Player import Player
from classes.Projectile import Projectile


class SurvivorsWorld(World):
    """Arena, in der der Spieler Gegnerwellen mit automatischem Feuer abwehrt.

    Die Welt zeigt die neuen räumlichen Abfragen und das Actor-Pooling:
    Projektile finden ihr Ziel mit ``find_nearest``, Gegner mit
    ``collision_group`` und gepoolte Projektile werden über ``ActorPool``
    wiederverwendet statt neu erzeugt.
    """

    def __init__(self):
        super().__init__(800, 600)

    def on_setup(self):
        self.add_background((16, 18, 30))
        self.player = Player((400, 300), world=self)
        self.projectiles = ActorPool(
            lambda: Projectile(world=self),
            initial_size=16,
            max_size=128,
            reset=self.reset_projectile,
        )
        self.enemies = []
        self.kills = 0
        self.fire_cooldown = 0
        self.spawn_cooldown = 30
        self.score = Text((16, 12), "Kills: 0")
        self.score.layer = 10

    def act(self):
        self.spawn_cooldown -= 1
        if self.spawn_cooldown <= 0:
            self.spawn_enemy()
            self.spawn_cooldown = max(12, 45 - self.kills)
        self.fire_cooldown -= 1
        if self.fire_cooldown <= 0:
            self.fire()
            self.fire_cooldown = 18

    def spawn_enemy(self):
        side = random.randrange(4)
        if side == 0:
            position = (random.randrange(self.width), 0)
        elif side == 1:
            position = (random.randrange(self.width), self.height - 1)
        elif side == 2:
            position = (0, random.randrange(self.height))
        else:
            position = (self.width - 1, random.randrange(self.height))
        self.enemies.append(Enemy(position, world=self))

    def fire(self):
        target = self.find_nearest(self.player, collision_group="enemy")
        if target is not None:
            self.projectiles.acquire(self.player.center, target=target)

    @staticmethod
    def reset_projectile(projectile, target):
        projectile.target = target
        projectile.damage = 10
        projectile.lifetime = 90

    def register_kill(self, enemy):
        self.kills += 1
        self.enemies.remove(enemy)
        self.score.value = f"Kills: {self.kills}"

    def game_over(self):
        mw.Text((self.width // 2 - 90, self.height // 2), "Game Over")
        self.stop()

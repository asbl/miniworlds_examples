from math import hypot
from random import randint, uniform

from miniworlds import Circle, Triangle, World


world = World(400, 400)
world.world_size_x = 1100
world.world_size_y = 1100
world.add_background((20, 26, 40))

player = Triangle((195, 199), (210, 170), (225, 199))
player.fill_color = (116, 239, 248)
player.costume.is_rotatable = True
player.direction = 0

cooldown = 0
bullets = set()
enemies = set()


@player.register
def act(self):
    global cooldown
    world.camera.from_actor(self)
    cooldown = max(0, cooldown - 1)


@player.register
def on_key_pressed_w(self):
    move_player(self, 3)


@player.register
def on_key_pressed_s(self):
    move_player(self, -2)


def move_player(ship, distance):
    ship.move(distance)
    x, y = ship.center
    ship.center = (
        min(world.world_size_x - 17, max(17, x)),
        min(world.world_size_y - 17, max(17, y)),
    )


@player.register
def on_key_pressed_a(self):
    self.turn_left(5)


@player.register
def on_key_pressed_d(self):
    self.turn_right(5)


@player.register
def on_key_down_space(self):
    global cooldown
    if cooldown:
        return
    cooldown = 12
    bullet = Circle.from_center(self.center, 4)
    bullet.fill_color = (176, 255, 92)
    bullet.direction = self.direction
    bullet.lifetime = 50
    bullets.add(bullet)

    @bullet.register
    def act(self):
        self.move(7)
        self.lifetime -= 1
        if self.lifetime == 0:
            bullets.remove(self)
            self.remove()

    @bullet.register
    def on_detecting_circle(self, enemy):
        if self not in bullets or enemy not in enemies:
            return
        bullets.remove(self)
        self.remove()
        enemies.remove(enemy)
        center, radius, direction = enemy.center, enemy.radius, enemy.direction
        enemy.remove()
        if radius >= 16:
            create_enemy(center, radius // 2, direction - 80)
            create_enemy(center, radius // 2, direction + 80)


def create_enemy(center, radius, direction=None):
    enemy = Circle.from_center(center, radius)
    enemy.fill_color = (randint(175, 255), randint(65, 155), randint(65, 185))
    enemy.speed = uniform(0.7, 1.6)
    enemy.scatter_frames = 18 if direction is not None else 0
    if direction is not None:
        enemy.direction = direction
    enemies.add(enemy)


@world.register
def act(self):
    for enemy in enemies:
        if enemy.scatter_frames:
            enemy.scatter_frames -= 1
        else:
            enemy.point_towards_actor(player)
        if hypot(enemy.center[0] - player.center[0], enemy.center[1] - player.center[1]) > enemy.radius + 10:
            enemy.move(enemy.speed)


for pos in ((210, 65), (95, 140), (322, 108), (284, 312), (130, 320)):
    create_enemy(pos, randint(16, 25))
for _ in range(24):
    create_enemy((randint(370, 1060), randint(370, 1060)), randint(12, 26))
world.run()

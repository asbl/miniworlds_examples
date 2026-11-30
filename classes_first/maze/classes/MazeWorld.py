import miniworlds as mw

from classes.Door import Door
from classes.Enemy import Enemy
from classes.Key import Key
from classes.Player import Player
from classes.Wall import Wall


class MazeWorld(mw.TiledWorld):
    def __init__(self):
        super().__init__(8, 8)
        self.tile_size = 64
        self.add_background((0, 0, 0, 255))

    def on_setup(self):
        tiles = [None, Wall, Player, Enemy, Key, Door]
        maze = [
            [1, 1, 1, 1, 1, 1, 1, 1],
            [1, 0, 0, 0, 1, 2, 0, 1],
            [1, 0, 1, 0, 1, 1, 0, 1],
            [1, 0, 1, 0, 0, 0, 0, 1],
            [1, 0, 1, 0, 1, 0, 0, 1],
            [1, 0, 1, 0, 1, 0, 0, 1],
            [1, 5, 1, 3, 4, 0, 0, 1],
            [1, 1, 1, 1, 1, 1, 1, 1],
        ]
        for row in range(len(maze)):
            for column in range(len(maze[row])):
                actor_cls = tiles[maze[row][column]]
                if actor_cls:
                    actor_cls((column, row))

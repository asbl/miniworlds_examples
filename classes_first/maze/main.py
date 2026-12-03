# Maze: die Tiled-World startet; Importe laden alle Klassen für den Editor.
from classes.MazeWorld import MazeWorld


world = MazeWorld()
world.build_level()
world.run()

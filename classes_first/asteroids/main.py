# Asteroids: Welt starten; die Importe laden alle Klassen auch für den Editor.
import random

from classes.MyWorld import MyWorld
from classes.Player import Player
from classes.Laser import Laser
from classes.Asteroid import Asteroid
from classes.Explosion import Explosion


random.seed()
my_world = MyWorld(400, 300)
my_world.run()

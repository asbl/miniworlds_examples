# RPG: Welt starten; die Importe laden alle Klassen auch für den Editor.
from classes.MyWorld import MyWorld
from classes.Player import Player
from classes.Wall import Wall
from classes.Torch import Torch
from classes.Fireplace import Fireplace
from classes.Door import Door


myworld = MyWorld()
myworld.build_level()
myworld.run()

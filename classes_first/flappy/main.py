# Flappy Bird: Welt starten; die Importe laden alle Klassen auch für den Editor.
from classes.MyWorld import MyWorld
from classes.Pipe import Pipe
from classes.Bird import Bird


world = MyWorld(800, 600)
world.run()

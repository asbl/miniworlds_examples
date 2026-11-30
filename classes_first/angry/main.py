# Angry Birds: Welt und Akteure starten; die Importe laden alle Klassen auch für den Editor.
from classes.MyWorld import MyWorld
from classes.Arrow import Arrow
from classes.Plattform import Plattform
from classes.Box import Box
from classes.Bird import Bird


world = MyWorld(1024, 700)
world.run()

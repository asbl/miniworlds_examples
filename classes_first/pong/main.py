# Pong: Welt starten; die Importe laden alle Klassen auch für den Editor.
from classes.PongWorld import PongWorld
from classes.Border import Border
from classes.Paddle import Paddle
from classes.Ball import Ball


world = PongWorld(800, 600)
world.run()

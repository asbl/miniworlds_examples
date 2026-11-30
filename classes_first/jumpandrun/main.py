# Jump & Run: Level und Plattformen starten; Importe laden alle Klassen für den Editor.
import miniworlds as mw

from classes.Level1 import Level1
from classes.Player import Player


level = Level1()

c = mw.Rectangle((0, 300), 400, 4)
c.physics.simulation = "manual"
c2 = mw.Rectangle((400, 360), 400, 4)
c2.direction = 10
c2.physics.simulation = "manual"
c2.physics.friction = 1

c3 = mw.Rectangle((400, 220), 80, 4)
c3.direction = 10
c3.physics.simulation = "manual"

p = Player((20, 20))
level.run()

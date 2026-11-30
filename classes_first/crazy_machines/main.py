# Crazy Machines: der Level-Manager startet die Welt; Importe laden alle Klassen für den Editor.
from classes.LevelManager import LevelManager
from classes.LevelBase import LevelBase
from classes.Level1 import Level1
from classes.Level2 import Level2
from classes.Level3 import Level3
from classes.Level4 import Level4
from classes.Level5 import Level5
from classes.Level6 import Level6
from classes.Level7 import Level7
from classes.Level8 import Level8
from classes.Level9 import Level9
from classes.LevelBruno1 import LevelBruno1
from classes.LevelEnd import LevelEnd
from classes.SelectorLabel import SelectorLabel
from classes.ObjectFactory import ObjectFactory
from classes.LineFactory import LineFactory
from classes.RectObjectFactory import RectObjectFactory
from classes.PinJointFactory import PinJointFactory
from classes.Cloud import Cloud
from classes.CloudFactory import CloudFactory
from classes.Trap import Trap
from classes.Wheel import Wheel
from classes.Marble import Marble
from classes.Base import Base


level_manager = LevelManager()
world = level_manager.get_current()
world.run()

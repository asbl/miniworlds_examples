import miniworlds as mw
from miniworlds import TiledWorld
from classes.Grass import Grass
from classes.Wall import Wall
from classes.Torch import Torch
from classes.Fireplace import Fireplace
from classes.Door import Door
from classes.Player import Player


class MyWorld(TiledWorld):

    def on_setup(self):
        self.pending_question = None
        self.question_widgets = []
        self.torch_button = None
        self.columns = 24
        self.rows = 14
        self.tile_size = 20
        self.add_background((255,255,255,255))
        for i in range(self.rows):
            for j in range(self.columns):
                g = Grass((j, i))
                g.static = True
        Wall((0, 4))
        Wall((1, 4))
        Wall((2, 4))
        Wall((3, 4))
        Wall((4, 4))
        Wall((5, 4))
        Wall((6, 4))
        Wall((6, 0))
        Wall((6, 1))
        Wall((6, 3))
        self.torch = Torch((10, 4))
        self.fireplace = Fireplace((10, 12))
        self.door = Door((6, 2))
        self.player = Player((8, 2))
        self.music.play("sounds/generated-ambient-loop.mp3")
        self.toolbar = mw.Toolbar()
        self.console = mw.Console()
        self.toolbar = self.layout.add_right(self.toolbar, size = 200)
        self.console = self.layout.add_bottom(self.console, size = 100)

    def on_message(self, data):
        if self.pending_question is not None and data in self.pending_question:
            callback = self.pending_question[data]
            self.clear_question()
            if callback:
                callback()
            return

        if data == "Fackel":
            fireplace = self.player.detect(Fireplace)
            if fireplace:
                self.console.newline("Du zündest die Feuerstelle an.")
                self.fireplace.burn()
                if self.torch_button is not None:
                    self.toolbar.remove(self.torch_button)
                    self.torch_button = None

    def ask_yes_no(self, message, on_yes, on_no=None):
        if self.pending_question is not None:
            return
        self.console.newline(message)
        label = mw.Label(message)
        buttons = mw.YesNoButton("Ja", "Nein")
        self.toolbar.add(label)
        self.toolbar.add(buttons)
        self.question_widgets.extend([label, buttons])
        self.pending_question = {"Ja": on_yes, "Nein": on_no}

    def clear_question(self):
        for widget in self.question_widgets:
            self.toolbar.remove(widget)
        self.question_widgets.clear()
        self.pending_question = None

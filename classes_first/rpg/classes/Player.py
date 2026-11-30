import miniworlds as mw
from miniworlds import Actor


class Player(Actor):

    def on_setup(self):
        self.add_costume("images/knight.png")
        self.costume.is_rotatable = False
        self.inventory = []
        self.is_blockable = True

    def on_key_down_w(self):
        if self.world.pending_question is None:
            self.move_in_direction("up")

    def on_key_down_s(self):
        if self.world.pending_question is None:
            self.move_in_direction("down")

    def on_key_down_a(self):
        if self.world.pending_question is None:
            self.move_in_direction("left")

    def on_key_down_d(self):
        if self.world.pending_question is None:
            self.move_in_direction("right")

    def on_detecting_torch(self, torch):
        def pick_up():
            self.inventory.append("Torch")
            self.world.torch.remove()
            self.world.console.newline("Du hebst die Fackel auf.")
            self.world.torch_button = mw.Button("Fackel", "images/torch.png")
            self.world.toolbar.add(self.world.torch_button)

        self.world.ask_yes_no(
            "Du findest eine Fackel. Möchtest du sie aufheben?",
            pick_up,
        )

    def on_detecting_wall(self, wall):
        self.undo_move()

    def on_detecting_door(self, door):
        if door.closed:
            self.undo_move()
            message = "Die Tür ist geschlossen... möchtest du sie öffnen"
            def open_door():
                self.world.door.open()
                self.world.console.newline("Du hast das Tor geöffnet.")
            self.world.ask_yes_no(message, open_door)
        else:
            self.world.console.newline("Du gehst durch das Tor...")

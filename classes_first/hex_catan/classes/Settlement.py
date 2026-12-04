from miniworlds import Actor


class Settlement(Actor):
    """Siedlung an einer Hex-Ecke; Nachbarecken dürfen keine Siedlung tragen."""

    color_name = "Red"

    def on_setup(self):
        self.layer = 1
        self.fill_color = (200, 30, 30)
        self.size = (0.25, 0.25)

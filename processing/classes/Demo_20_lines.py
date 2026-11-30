import miniworlds as mw

class Demo_20_lines(mw.World):
    def on_setup(self):
        self.size = (200,200)

    def act(self):
        last, current = self.mouse.get_last_position(), self.mouse.get_position()
        if last and current:
            mw.Line(last, current)

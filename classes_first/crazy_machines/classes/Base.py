import miniworlds as mw
from miniworlds import Line


class Base(Line):
    def on_setup(self):
        self.thickness = 1

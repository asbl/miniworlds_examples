import miniworlds as mw

class Demo_29_star(mw.World):
    def on_setup(self):
        self.size = (100,100)
        a = mw.Triangle((50,0), (20, 70), (80,70))
        b = mw.Triangle((50,90), (20, 20), (80,20))
        a.border = 0
        b.border = 0

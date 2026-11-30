import miniworlds as mw

class Demo_31_blackandwhite(mw.World):
    def on_setup(self):
        self.size = (100,100)
        a = mw.Rectangle((10,10),40,40)
        a.fill_color = (0,0,0)
        b = mw.Rectangle((50,10),40,40)
        b.fill_color = (255, 255, 255)
        c = mw.Rectangle((10,50),40,40)
        c.fill_color = (255, 255, 255)
        d = mw.Rectangle((50,50),40,40)
        d.fill_color = (0, 0, 0)

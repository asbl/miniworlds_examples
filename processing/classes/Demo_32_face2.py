import miniworlds as mw

class Demo_32_face2(mw.World):
    def on_setup(self):
        self.size = (100,100)
        bg = mw.Circle.from_center((50,50),50)
        bg.fill_color = (0,0,0)
        mw.Arc.from_center((50,80),40,20, 180, 360)
        mw.Circle.from_center((30,30),10)
        mw.Circle.from_center((70,30),10)
        c = mw.Circle.from_center((70,30),5)
        d = mw.Circle.from_center((30,30),5)
        c.fill_color = (0, 0, 0)
        d.fill_color = (0, 0, 0)
        mw.Line((50,50),(50,70))

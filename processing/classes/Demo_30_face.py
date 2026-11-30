import miniworlds as mw

class Demo_30_face(mw.World):
    def on_setup(self):
        self.size = (100,100)
        mw.Circle.from_center((50,50),50)
        mw.Arc.from_center((50,80),40,20, 180, 360)
        mw.Circle.from_center((30,30),10)
        mw.Circle.from_center((70,30),10)
        mw.Line((50,50),(50,70))

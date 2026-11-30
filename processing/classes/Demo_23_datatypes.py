import miniworlds as mw

class Demo_23_datatypes(mw.World):
    def on_setup(self):
        self.size = (100,100)
        print(type("Hello World"))
        print(type(mw.Line((10,10), (100,100))))
        print(type(17))

import miniworlds as mw

class Demo_43_rangle(mw.World):
    def on_setup(self):
        for i in range(0,10):
            print(i)
        for i in range(0,10, 2):
            print(i)

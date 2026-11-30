import miniworlds as mw

class Demo_18_indentation(mw.World):
    print(2)

    def on_setup(self):
        self.size = (120,210)
        print(1)

    def act(self):
        print(3)

    print(4)

import miniworlds as mw

class Demo_56_diagram(mw.World):
    def on_setup(self):
        self.size = (400, 240)
        months = []
        months.append(1.9)
        months.append(2.5)
        months.append(5.9)
        months.append(10.3)
        months.append(14.6)
        months.append(18.1)
        months.append(20)
        months.append(19.6)
        months.append(15.7)
        months.append(10.9)
        months.append(6.2)
        months.append(2.8)
        i = 0
        for month in months:
            mw.Rectangle.from_topleft((0,i), month * 10, 20)
            n = mw.Number.from_topleft((200,i), month)
            n.font_size = 10
            i = i + 20

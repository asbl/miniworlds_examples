from miniworlds import Line, World

world = World(200, 200)


@world.register
def act(self):
    start = self.mouse.get_last_position()
    end = self.mouse.get_position()
    if start is not None and end is not None and start != end:
        Line(start, end)


world.run()

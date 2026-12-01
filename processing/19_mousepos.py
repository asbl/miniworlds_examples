from miniworlds import Circle, World

world = World()
marker = Circle.from_center((200, 200), 40)
marker.fill_color = (255, 255, 255, 100)


@world.register
def act(self):
    position = self.mouse.position
    if position is not None and position != marker.center:
        marker.center = position


world.run()

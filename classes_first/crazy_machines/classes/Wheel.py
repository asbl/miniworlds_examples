import miniworlds as mw


class Wheel:
    def __init__(self, position, size, count):
        for i in range(count):
            line = mw.Line(
                (position[0], position[1] + size / 2),
                (position[0], position[1] - size / 2),
            )
            line.direction = 0 + ((180 / count) * i)
            line.border_color = (255, 255, int(360 / count))

            @line.register
            def act(self):
                self.direction += 1

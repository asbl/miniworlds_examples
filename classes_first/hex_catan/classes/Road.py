class Road:
    """Straße entlang einer Hex-Kante, als Linie auf den Hintergrund gezeichnet."""

    COLOR = (90, 60, 30)
    WIDTH = 6

    def __init__(self, edge):
        self.edge = edge
        self.position = edge.position

    def draw(self, background):
        first, second = self.edge.get_neighbour_corners()
        background.draw_line(first.to_pixel(), second.to_pixel(), self.COLOR, self.WIDTH)

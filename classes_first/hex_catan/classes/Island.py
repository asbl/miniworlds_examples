class Island:
    """Baut die 19 Landfelder der Insel und zeichnet ihre Hex-Polygone."""

    TERRAIN_TYPES = [
        ("forest", (0, 120, 0)),
        ("field", (220, 180, 60)),
        ("pasture", (120, 200, 60)),
        ("mountain", (150, 150, 150)),
        ("hill", (200, 90, 30)),
    ]
    DICE_NUMBERS = (5, 6, 9, 10)
    LAND_ROWS = [
        (1, range(2, 5)),
        (2, range(2, 6)),
        (3, range(1, 6)),
        (4, range(2, 6)),
        (5, range(2, 5)),
    ]

    def __init__(self, world):
        self.world = world
        self.land = {}

    def build(self):
        for row, columns in self.LAND_ROWS:
            for column in columns:
                position = (column, row)
                tile = self.world.get_tile(position)
                index = len(self.land)
                tile.terrain, color = self.TERRAIN_TYPES[index % len(self.TERRAIN_TYPES)]
                tile.data["dice_number"] = self.DICE_NUMBERS[index % len(self.DICE_NUMBERS)]
                self.land[position] = tile
                points = [corner.to_pixel() for corner in tile.get_neighbour_corners()]
                self.world.background.draw_polygon(points, fill=color)
        self.land[(3, 3)].data["dice_number"] = 8

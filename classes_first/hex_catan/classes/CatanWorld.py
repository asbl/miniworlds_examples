from miniworlds import HexWorld

from classes.Island import Island
from classes.Road import Road
from classes.Settlement import Settlement


class CatanWorld(HexWorld):
    """7x7-Hexwelt mit einer Insel aus 19 Landfeldern.

    Linksklick baut eine Siedlung an einer freien Ecke, Rechtsklick eine
    Straße an einer Kante, Leertaste würfelt die Erträge der Siedlungen.
    """

    def __init__(self):
        super().__init__(7, 7, tile_size=40)
        self.settlements = {}
        self.roads = {}

    def on_setup(self):
        self.background.grid = True
        self.island = Island(self)
        self._island_built = False

    def act(self):
        # HexWorld builds its tiles after on_setup, so the island is built on
        # the first tick, when get_tile() can resolve positions.
        if not self._island_built:
            self.island.build()
            self._island_built = True

    def on_mouse_left_down(self, position):
        corner = self.get_corner_from_pixel(position)
        if corner is None or not self.can_build_settlement(corner):
            return
        self.settlements[corner.position] = Settlement(corner.position, world=self)

    def on_mouse_right_down(self, position):
        edge = self.get_edge_from_pixel(position)
        if edge is None or not self.can_build_road(edge):
            return
        road = Road(edge)
        road.draw(self.background)
        self.roads[edge.position] = road

    def on_key_down_space(self):
        print("Gains for roll 8:", self.collect(8))

    def touches_land(self, part):
        return any(tile.position in self.island.land for tile in part.get_neighbour_tiles())

    def can_build_settlement(self, corner):
        if not self.touches_land(corner) or corner.position in self.settlements:
            return False
        return all(
            neighbour.position not in self.settlements
            for neighbour in corner.get_neighbour_corners()
        )

    def can_build_road(self, edge):
        if not self.touches_land(edge) or edge.position in self.roads:
            return False
        return any(corner.position in self.settlements for corner in edge.get_neighbour_corners())

    def collect(self, dice_roll):
        gains = []
        for tile in self.island.land.values():
            if tile.data["dice_number"] != dice_roll:
                continue
            for corner in tile.get_neighbour_corners():
                settlement = self.settlements.get(corner.position)
                if settlement is not None:
                    gains.append((settlement.color_name, tile.terrain))
        return gains

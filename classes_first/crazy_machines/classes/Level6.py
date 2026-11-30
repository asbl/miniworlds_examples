import miniworlds as mw
from classes.LevelBase import LevelBase
from classes.CloudFactory import CloudFactory


class Level6(LevelBase):
    def on_setup(self):
        super().on_setup()
        cloud_factory = CloudFactory(self, 100)
        cloud_factory.add_to_level(1)
        self.selected_object = cloud_factory
        self.start_marker.center = (100, 100)
        mw.Line((50, 90), (150, 150))
        self.end_marker.center = (350, 280)

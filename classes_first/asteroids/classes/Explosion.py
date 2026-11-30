import miniworlds as mw
from miniworlds import Actor


class Explosion(Actor):

    def on_setup(self):
        self.size = (128, 128)
        self.add_costume()
        self.costume.add_images(
            [
                "images/explosion00.png",
                "images/explosion01.png",
                "images/explosion02.png",
                "images/explosion03.png",
                "images/explosion04.png",
                "images/explosion05.png",
                "images/explosion06.png",
                "images/explosion07.png",
                "images/explosion08.png",
            ]
        )
        self.costume.animation_speed = 10
        self.costume.is_animated = True
        mw.ActionTimer(24, self.remove, None)

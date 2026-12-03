import miniworlds as mw
from miniworlds_physics import PhysicsWorld as World
from classes.Marble import Marble


class LevelBase(World):
    def __init__(self, level_manager):
        super().__init__()
        self.level_manager = level_manager
        self.selected_object = None
        self.objects = []
        self.rows = 400
        self.columns = 400
        self.start_marker = None
        self.timer = None
        self.end_marker = None
        self.status = "waiting"  # "waiting", "started", "won", "lost"

    def on_setup(self):
        self.window.reset()
        self.add_background((238, 240, 245, 255))
        self.status = "waiting"  # "waiting", "started", "won", "lost"
        self.timer = mw.Number((10, 10))
        self.timer.physics.simulation = None
        self.timer.set_value(10)
        toolbar = mw.Toolbar()
        self.toolbar = self.layout.add_right(toolbar, size=200)
        self.start_marker = mw.Circle((-100, -100))
        self.start_marker.color = (100, 200, 200)
        self.start_marker.physics.simulation = None
        self.end_marker = mw.Circle((-100, -100))
        self.end_marker.color = (0, 200, 0)
        self.end_marker.physics.simulation = None

        @self.end_marker.register
        def on_detecting_actor(self, other):
            if isinstance(other, Marble):
                self.world.win()

    def on_key_down_space(self):
        if self.is_running and self.status == "waiting":
            self.status = "started"
            actor = Marble(self.start_marker.center)

            @actor.register
            def act(self):
                if self.y > 400:
                    self.world.loose()

        elif self.status == "won":
            self.level_manager.next_level()
        elif self.status == "lost":
            self.level_manager.same_level()

    def on_mouse_left(self, mouse_pos):
        if self.selected_object:
            self.selected_object.on_down(mouse_pos)

    def on_mouse_motion(self, mouse_pos):
        if self.selected_object:
            self.selected_object.on_motion(mouse_pos)

    def act(self):
        """If status is started, countdown timer to zero.
        If counter value is zero, the level is lost.
        """
        if self.status == "started" and self.frame % 60 == 0:
            self.timer.sub(1)
            if self.timer.get_value() == 0:
                self.loose()

    def win(self):
        self.stop()
        t = mw.Text((100, 100), "You won!")
        t.physics.simulation = None
        self.status = "won"

    def loose(self):
        self.stop()
        t = mw.Text((100, 100), "You lost!")
        t.physics.simulation = None
        self.status = "lost"

    def select_object(self, selected):
        self.selected_object = selected
        for obj in self.objects:
            obj.selector_label.background_color = (150, 150, 150)
        selected.selector_label.background_color = (255, 0, 0)
        self.selected_object.saved_mouse_pos = None

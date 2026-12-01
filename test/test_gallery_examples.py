"""Run regression cases against Miniworlds with a headless SDL display."""

import os
import subprocess
import sys
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]


def run_example(path):
    import runpy

    import pygame
    from miniworlds.base.app import App

    update = App._update
    first_player_position = None
    fired = False
    frames = 0

    def post_key(event, key):
        pygame.event.post(pygame.event.Event(event, key=key, mod=0, unicode=pygame.key.name(key)))

    async def probe(app):
        nonlocal frames, first_player_position, fired
        frames += 1
        if path.name == "20_lines.py" and frames in (3, 5):
            pos = (25, 30) if frames == 3 else (150, 100)
            pygame.event.post(pygame.event.Event(pygame.MOUSEMOTION, pos=pos, rel=(10, 10), buttons=(0, 0, 0)))
        if path.parent.name == "maze":
            if frames == 2:
                post_key(pygame.KEYDOWN, pygame.K_RIGHT)
            if frames == 3:
                post_key(pygame.KEYUP, pygame.K_RIGHT)
        if path.parent.name == "rpg":
            if frames == 2:
                post_key(pygame.KEYDOWN, pygame.K_w)
            if frames == 3:
                post_key(pygame.KEYUP, pygame.K_w)
        if path.name == "geometry_shooter.py":
            if frames == 2:
                post_key(pygame.KEYDOWN, pygame.K_w)
            if frames == 8:
                post_key(pygame.KEYUP, pygame.K_w)
            if frames == 11:
                post_key(pygame.KEYDOWN, pygame.K_SPACE)
            if frames == 13:
                post_key(pygame.KEYUP, pygame.K_SPACE)
        await update(app)

        surface = pygame.display.get_surface()
        if path.name == "geometry_shooter.py":
            ship = next(actor for actor in App.get_running_world().actors if type(actor).__name__ == "Triangle")
            if frames == 1:
                first_player_position = ship.center
            if frames == 12:
                fired = any(getattr(actor, "lifetime", None) for actor in ship.world.actors)
            if frames == 24:
                assert ship.center != first_player_position
                assert fired, "space must create a visible projectile"
        if path.parent.name == "maze":
            player = next(actor for actor in App.get_running_world().actors if type(actor).__name__ == "Player")
            if frames == 1:
                first_player_position = player.position
            if frames == 24:
                assert player.position != first_player_position
                assert len(set(pygame.surfarray.array2d(surface)[::10, ::10].ravel())) > 1
        if frames == 24:
            assert surface is not None
            if path == ROOT / "classes_first/rpg/main.py":
                assert surface.get_at((10, 90)) != surface.get_at((10, 110)), "the first wall must be visible"
                world = next(world for world in app.running_worlds if type(world).__name__ == "MyWorld")
                assert world.player.position == (8, 1)
            if path.name == "53_edge_detection.py":
                colors = {tuple(surface.get_at((x, y)))[:3]
                          for x in range(0, 600, 4) for y in range(0, 400, 4)}
                assert (0, 0, 0) in colors and (255, 255, 255) in colors
            app.quit()

    App._update = probe
    sys.path.insert(0, str(path.parent))
    try:
        runpy.run_path(str(path), run_name="__main__")
    except SystemExit as error:
        assert error.code in (0, None)
    assert frames == 24


@pytest.mark.parametrize("filename", [
    "classes_first/maze/main.py",
    "classes_first/rpg/main.py",
    "objects_first/rpg/rpg.py",
    "objects_first/top_down_geometry_shooter/geometry_shooter.py",
    "processing/20_lines.py",
    "processing/53_edge_detection.py",
])
def test_example_draws_and_accepts_input(filename):
    path = ROOT / filename
    env = {
        **os.environ,
        "SDL_VIDEODRIVER": "dummy",
        "SDL_AUDIODRIVER": "dummy",
        "MINIWORLDS_TEST_FAST": "1",
    }
    result = subprocess.run(
        [sys.executable, __file__, str(path)], cwd=path.parent, env=env,
        capture_output=True, text=True, timeout=30,
    )
    assert result.returncode == 0, result.stdout + result.stderr


if __name__ == "__main__":
    run_example(Path(sys.argv[1]))

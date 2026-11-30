import sys
from pathlib import Path
from types import ModuleType, SimpleNamespace


ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "classes_first" / "crazy_machines"


def _load_crazy_machines_objects():
    """Load the factory classes from their editor-style class files."""
    if "miniworlds" not in sys.modules:
        miniworlds = ModuleType("miniworlds")
        for name in ("CounterLabel", "Line", "World", "Actor", "Circle", "Rectangle"):
            setattr(miniworlds, name, type(name, (), {}))
        sys.modules["miniworlds"] = miniworlds
    sys.path.insert(0, str(EXAMPLE))
    from classes.LineFactory import LineFactory
    from classes.ObjectFactory import ObjectFactory
    return SimpleNamespace(ObjectFactory=ObjectFactory, LineFactory=LineFactory)


def test_all_example_python_files_compile():
    for path in ROOT.rglob("*.py"):
        compile(path.read_text(encoding="utf-8"), path, "exec")


def test_object_factory_ignores_clicks_after_object_limit_is_reached():
    objects = _load_crazy_machines_objects()
    factory = object.__new__(objects.ObjectFactory)
    factory.needs_two_clicks = True
    factory.saved_mouse_pos = None
    factory.selector_label = SimpleNamespace(get_value=lambda: 0)
    factory.world = SimpleNamespace(camera=SimpleNamespace(is_in_screen=lambda position: True))

    factory.on_down((10, 10))

    assert factory.saved_mouse_pos is None


def test_line_factory_respects_object_limit():
    objects = _load_crazy_machines_objects()
    factory = object.__new__(objects.LineFactory)
    factory.saved_mouse_pos = (0, 0)
    factory.max_length = 100
    factory.selector_label = SimpleNamespace(get_value=lambda: 0)
    factory.world = SimpleNamespace(distance_to=lambda first, second: 20)

    assert not factory.valid_placement((10, 10))

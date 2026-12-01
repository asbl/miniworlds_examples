"""Examples must open in miniworlds-editor with a usable UML class diagram.

The editor treats a directory as a project only when ``project.toml`` exists;
otherwise the sidebar starts on the file list. Its class diagram reads the
top-level classes of every ``.py`` file, with one class per
``classes/<Name>.py`` being the native project layout.
"""

import ast
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "examples.json"

# Per request the objects_first examples stay untouched; only the other
# categories are converted to the editor's project layout.
SKIP_PREFIXES = ("objects_first/",)

# Public miniworlds classes the UML analyzer can resolve to a stereotype.
KNOWN_BASES = {
    "World", "TiledWorld", "HexWorld", "Actor", "Text", "TextBox", "Number",
    "Rectangle", "Line", "Ellipse", "Polygon", "Triangle", "Arc", "Circle",
    "Sensor", "CircleSensor", "Appearance", "Background", "Costume",
    "Vector", "Rect", "Toolbar", "Console", "Dialog", "Overlay",
}


def _examples():
    return [
        item for item in json.loads(MANIFEST.read_text(encoding="utf-8"))["examples"]
        if not item["path"].startswith(SKIP_PREFIXES) and not item.get("split_sketches")
    ]


def _classes(source: str, path: Path):
    tree = ast.parse(source, filename=str(path))
    return [node for node in tree.body if isinstance(node, ast.ClassDef)]


def _base_name(base):
    """mw.World -> World, World -> World, Generic[T] -> Generic."""
    if isinstance(base, ast.Name):
        return base.id
    if isinstance(base, ast.Attribute):
        return base.attr
    if isinstance(base, ast.Subscript):
        return _base_name(base.value)
    return None


def _class_files(directory: Path):
    return sorted((directory / "classes").glob("*.py"))


def test_every_example_is_an_editor_project():
    for item in _examples():
        directory = ROOT / item["path"]
        project = (directory / "project.toml").read_text(encoding="utf-8")
        assert "[project]" in project, item["path"]
        assert 'entry = "main.py"' in project, item["path"]
        assert (directory / "main.py").is_file(), item["path"]

        files = _class_files(directory)
        assert files, f"{item['path']}: no classes found"
        names = set()
        for path in files:
            classes = _classes(path.read_text(encoding="utf-8"), path)
            assert len(classes) == 1, f"{path}: expected exactly one top-level class"
            assert classes[0].name == path.stem, f"{path}: class name must match file name"
            names.add(path.stem)
        assert len(names) == len(files), f"{item['path']}: duplicate class names"

        main_source = (directory / "main.py").read_text(encoding="utf-8")
        assert "from classes." in main_source, f"{item['path']}: main.py imports no classes"


def test_no_top_level_classes_outside_classes_directory():
    for item in _examples():
        directory = ROOT / item["path"]
        class_dir = directory / "classes"
        for path in directory.rglob("*.py"):
            if "__pycache__" in path.parts or path.parent == class_dir:
                continue
            assert not _classes(path.read_text(encoding="utf-8"), path), (
                f"{path}: move top-level classes into classes/<Name>.py"
            )


def test_every_example_has_a_class_with_a_known_miniworlds_base():
    for item in _examples():
        directory = ROOT / item["path"]
        files = _class_files(directory)
        user_classes = {path.stem for path in files}
        found = False
        for path in files:
            for node in _classes(path.read_text(encoding="utf-8"), path):
                bases = {name for base in node.bases if (name := _base_name(base))}
                if bases & KNOWN_BASES or bases & user_classes:
                    found = True
        assert found, f"{item['path']}: no class resolves to a public miniworlds base"

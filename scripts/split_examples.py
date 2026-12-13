#!/usr/bin/env python3
"""Generate the per-example repositories from this repository.

This repository is the single source of truth. The ``miniworlds-ex-*``
repositories and ``miniworlds_gallery`` are generated artifacts: never edit
them by hand, change the source here and publish a tag instead.

Usage::

    python3 scripts/split_examples.py --check              # CI: detect drift
    python3 scripts/split_examples.py --publish            # sync the 21 repos
    python3 scripts/split_examples.py --publish --update-gallery
    python3 scripts/split_examples.py --check --gallery-json gallery.json

``--publish`` requires GH_TOKEN (or GITHUB_TOKEN) with ``repo`` scope.
Nothing is written unless ``--publish`` or ``--update-gallery`` is given.
"""

from __future__ import annotations

import argparse
import ast
import base64
import hashlib
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "examples.json"
GALLERY_BRANCH = "main"
EXAMPLE_BRANCH = "main"
SKIP_DIRS = {"__pycache__", ".git", ".vscode"}
SKIP_SUFFIXES = (".pyc", ".pyo")


# ---------------------------------------------------------------------------
# Pure helpers (unit-tested in test/test_split_examples.py)
# ---------------------------------------------------------------------------

def _validate_manifest(manifest: dict) -> dict:
    examples = manifest.get("examples")
    if not examples:
        raise ValueError("examples.json contains no examples")
    paths = [item["path"] for item in examples]
    repos = [item["repo"] for item in examples]
    if len(set(paths)) != len(paths) or len(set(repos)) != len(repos):
        raise ValueError("examples.json contains duplicate paths or repositories")
    return manifest


def load_manifest(path: Path = MANIFEST) -> dict:
    """Load and validate examples.json from the working tree."""
    manifest = _validate_manifest(json.loads(path.read_text(encoding="utf-8")))
    for item in manifest["examples"]:
        if not (ROOT / item["path"]).is_dir():
            raise ValueError(f"missing source directory: {item['path']}")
    return manifest


def manifest_at_ref(ref: str) -> dict:
    """Read examples.json from a git ref (used by --check --source-ref).

    Titles and the example list live in the manifest, so a drift check against
    a published tag must not mix the tag's files with the current manifest.
    """
    data = subprocess.check_output(["git", "-C", str(ROOT), "show", f"{ref}:examples.json"])
    return _validate_manifest(json.loads(data))


def git_blob_sha(data: bytes) -> str:
    """SHA-1 as Git computes it for a blob (needed for tree comparisons)."""
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def readme_text(spec: dict, source_sha: str, main_file: str | None) -> str:
    source = spec.get("source", "https://github.com/asbl/miniworlds_examples")
    source_link = f"{source}/tree/{source_sha}/{spec['path']}"
    lines = [
        f"# miniworlds-Beispiel: {spec['title']}",
        "",
        "> **Automatisch erzeugt – nicht direkt bearbeiten.**",
        "> Änderungen gehören in "
        f"[asbl/miniworlds_examples]({source_link}).",
        "",
        f"Kopie von `{spec['path']}` (Kategorie `{spec['category']}`). "
        "Der Stand dieses Repositorys wird nur durch einen Tag im Quellrepo aktualisiert.",
        "",
        "## Starten",
        "",
        "```sh",
        "python3 -m pip install miniworlds",
    ]
    if main_file:
        lines.append(f"python3 {main_file}")
    lines += [
        "```",
        "",
        "Bei Beispielen mit `requirements.txt` stattdessen "
        "`python3 -m pip install -r requirements.txt` verwenden.",
        "",
        "## Lizenz",
        "",
        f"{spec['license']}. Details in `LICENSE.md` sowie in mitgelieferten "
        "Lizenzdateien des Beispiels. Hinweise zu Medien: "
        f"{source}/blob/{source_sha}/ASSET_LICENSES.md",
        "",
    ]
    return "\n".join(lines)


def generated_files(
    spec: dict, source_sha: str, source_files: dict[str, bytes] | None = None
) -> dict[str, bytes]:
    """All files that must exist in a generated repository (path -> bytes)."""
    if source_files is None:
        source_dir = ROOT / spec["path"]
        source_files = {}
        for path in sorted(source_dir.rglob("*")):
            relative = path.relative_to(source_dir)
            if path.is_dir() or any(part in SKIP_DIRS for part in relative.parts):
                continue
            if path.suffix in SKIP_SUFFIXES:
                continue
            source_files[relative.as_posix()] = path.read_bytes()
    files = dict(source_files)

    python_files = sorted(
        name for name in files if name.endswith(".py") and not name.startswith("test")
    )
    main_file = "main.py" if "main.py" in python_files else (python_files[0] if python_files else None)
    files["README.md"] = readme_text(spec, source_sha, main_file).encode("utf-8")
    files["LICENSE.md"] = (ROOT / "LICENSE.md").read_bytes()
    return dict(sorted(files.items()))


def expected_tree(files: dict[str, bytes]) -> dict[str, str]:
    return {path: git_blob_sha(data) for path, data in files.items()}


def tree_diff(expected: dict[str, str], remote: dict[str, str]) -> dict[str, list[str]]:
    """Return added/changed/removed paths between two path->sha mappings."""
    return {
        "added": sorted(set(expected) - set(remote)),
        "changed": sorted(
            path for path in set(expected) & set(remote) if expected[path] != remote[path]
        ),
        "removed": sorted(set(remote) - set(expected)),
    }


SKETCH_TITLES = {
    "01": "Erste Welt",
    "02": "Punkt",
    "03": "Linie",
    "07_ellipse from_center": "Ellipse vom Mittelpunkt",
    "34_flappy1": "Flappy – Teil 1",
    "34_b_flappy2": "Flappy – Teil 2",
    "34_c_flappy3": "Flappy – Teil 3",
    "43_rangle": "Zahlenfolgen mit range",
}

# Kuratierte Kurzbeschreibung und Themen-Tags pro Skizze (stem -> (text, tags)).
# Die Tags ergänzen das category-typische „objects_first“ im Katalog.
SKETCH_INFO: dict[str, tuple[str, list[str]]] = {
    "01": ("Erstellt eine leere World und startet das Programm mit world.run().", ["grafik", "leicht"]),
    "02": ("Setzt mit Point einen Punkt an die Koordinaten (10, 10).", ["grafik", "leicht"]),
    "03": ("Zeichnet mit Line eine Strecke zwischen zwei Koordinaten.", ["grafik", "leicht"]),
    "04_circle": ("Zeichnet mit Circle einen Kreis in der Weltmitte.", ["grafik", "leicht"]),
    "05_rectangle": ("Zeichnet mit Rectangle ein Rechteck aus Position, Breite und Höhe.", ["grafik", "leicht"]),
    "06_ellipse": ("Zeichnet mit Ellipse eine Form, deren Breite und Höhe sich unterscheiden.", ["grafik", "leicht"]),
    "07_ellipse from_center": ("Platziert eine Ellipse mit Ellipse.from_center() über ihren Mittelpunkt.", ["grafik", "koordinaten", "leicht"]),
    "08_arc": ("Zeichnet mit Arc.from_center() einen Kreisbogen zwischen zwei Winkeln.", ["grafik", "leicht"]),
    "09_triangle": ("Zeichnet mit Triangle ein Dreieck aus drei Eckpunkten und färbt es gelb.", ["grafik", "leicht"]),
    "10_polygon": ("Übergibt Polygon eine Liste mit den Koordinaten der Eckpunkte.", ["grafik", "leicht"]),
    "11_color": ("Färbt drei Rechtecke mit RGB-Werten rot, grün und blau.", ["grafik", "farben", "leicht"]),
    "12_border": ("Zeichnet Umrandungen und verändert Farbe und Dicke des Randes.", ["grafik", "farben", "leicht"]),
    "13_board": ("Setzt die Weltgröße und zeichnet ein gelb umrandetes Rechteck auf weißem Hintergrund.", ["grafik", "leicht"]),
    "14_house": ("Zeichnet eine rote Hauswand mit gelber Umrandung.", ["grafik", "formen", "leicht"]),
    "15_house2": ("Kombiniert ein Rechteck und ein Dreieck zu einem Haus mit Dach.", ["grafik", "formen", "leicht"]),
    "16_setupact": ("Gibt beim Start und in der Schleife Meldungen aus, um on_setup() und act() zu zeigen.", ["animation", "leicht"]),
    "17_framerate": ("Setzt Bildrate und Ausführungstakt und gibt den aktuellen Frame aus.", ["animation", "mittel"]),
    "18_indentation": ("Zeigt mit print(), welche Anweisungen zu den eingerückten Funktionsblöcken gehören.", ["programmierung", "funktionen", "leicht"]),
    "19_mousepos": ("Lässt einen halbtransparenten Kreis dem Mauszeiger folgen.", ["maus", "leicht"]),
    "20_lines": ("Verbindet die Mausposition mit dem vorherigen Punkt und zeichnet eine Linie.", ["maus", "grafik", "leicht"]),
    "21_keyboard": ("Zeichnet beim Drücken von A oder B eine rote oder grüne Ellipse.", ["tastatur", "events", "leicht"]),
    "21_mousepressed": ("Zeichnet Ellipsen am Mauszeiger und setzt per Links- oder Rechtsklick die Farbe der Welt.", ["maus", "events", "leicht"]),
    "22_random": ("Zeichnet beim Drücken von A eine Ellipse in einer zufälligen RGB-Farbe.", ["zufall", "leicht"]),
    "23_datatypes": ("Gibt mit type() die Typen eines Strings, eines Line-Objekts und einer Ganzzahl aus.", ["programmierung", "leicht"]),
    "24_position": ("Ändert mit A und D die x-Koordinate eines Kreises.", ["koordinaten", "leicht"]),
    "26_globallocal1": ("Liest beim Drücken von A eine außerhalb der Funktion definierte Variable.", ["programmierung", "mittel"]),
    "26_globallocal2": ("Erhöht beim Drücken von A mit global den Wert einer außerhalb der Funktion definierten Variable.", ["programmierung", "mittel"]),
    "27_moving": ("Erhöht in jedem Frame die x-Koordinate eines Kreises um eins.", ["animation", "bewegung", "leicht"]),
    "28_moving_modulo": ("Setzt einen Kreis am rechten Rand mit dem Modulo-Operator wieder nach links.", ["animation", "bewegung", "mittel"]),
    "29_star": ("Setzt zwei Dreiecke so zusammen, dass ein Stern entsteht.", ["grafik", "formen", "leicht"]),
    "30_face": ("Zeichnet ein Gesicht aus Kreisen, Augen und Mund.", ["grafik", "formen", "leicht"]),
    "31_blackandwhite": ("Zeichnet aus vier Rechtecken ein schwarz-weißes Kachelmuster.", ["grafik", "farben", "leicht"]),
    "32_face2": ("Baut ein Gesicht aus Kreisen, Bögen und Linien mit from_center().", ["grafik", "funktionen", "mittel"]),
    "33_text": ("Zeigt „Hello World“ mit einer festgelegten Schriftgröße, Umrandung und Drehung.", ["grafik", "text", "leicht"]),
    "34_flappy1": ("Lässt ein Hindernis von rechts nach links wandern (Flappy-Vorstufe).", ["spiel", "animation", "mittel"]),
    "34_b_flappy2": ("Ergänzt das wandernde Hindernis um einen Kreis, der zunehmend schneller fällt.", ["spiel", "animation", "mittel"]),
    "34_c_flappy3": ("Lässt den Kreis bei Tastendruck aufsteigen und stoppt die Welt beim Aufprall auf das Hindernis.", ["spiel", "kollisionen", "schwer"]),
    "35_for_loop": ("Wiederholt das Zeichnen von Formen mit einer for-Schleife.", ["schleifen", "leicht"]),
    "35_for_loop2": ("Zeichnet mit einer for-Schleife abwechselnd rote und weiße Rechtecke.", ["schleifen", "leicht"]),
    "36_graph": ("Zeichnet den Graphen einer linearen Funktion punktweise mit range().", ["schleifen", "grafik", "mittel"]),
    "37_for_loop_nested": ("Verschachtelte for-Schleifen zeichnen ein Raster aus Formen.", ["schleifen", "mittel"]),
    "38_while_loop": ("Zeichnet Formen mit einer while-Schleife, bis eine Bedingung gilt.", ["schleifen", "mittel"]),
    "39_random_rectangle": ("Zeichnet 200 zufällige Rechtecke mit unterschiedlicher Größe und Farbe.", ["zufall", "grafik", "leicht"]),
    "40_is_left": ("Prüft die Position zufälliger Kreise und färbt Kreise in der linken Hälfte rot.", ["funktionen", "mittel"]),
    "41_flight and persecution": ("Bewegt einen Kreis mit der Maus. Ein Kreis verfolgt ihn, ein anderer weicht ihm aus.", ["maus", "bewegung", "spiel", "mittel"]),
    "43_rangle": ("Gibt mit range() zwei Zahlenfolgen mit unterschiedlichen Schrittweiten aus.", ["programmierung", "schleifen", "leicht"]),
    "44_rectangles": ("Zeichnet ein Rechteckraster und berechnet aus der Position jedes Rechtecks seinen Grauwert.", ["grafik", "schleifen", "leicht"]),
    "45_rectangles2": ("Setzt mit world.draw Füllfarbe und Rand für die Rechtecke eines Graustufenrasters.", ["grafik", "schleifen", "leicht"]),
    "46_vector_driving": ("Steuert eine Figur mit Vektoren und Geschwindigkeit.", ["vektoren", "bewegung", "mittel"]),
    "47_vector": ("Zeichnet vom Mittelpunkt zur Maus eine Linie mit konstanter Länge.", ["vektoren", "mittel"]),
    "48_vector_accelerate": ("Beschleunigt einen Kreis in Richtung der Maus mit begrenzter Höchstgeschwindigkeit.", ["vektoren", "maus", "schwer"]),
    "49_string_handling": ("Liest die Breite eines Textobjekts und zentriert es horizontal.", ["programmierung", "text", "leicht"]),
    "50_background_to_array": ("Liest die Hintergrundpixel in ein Array und setzt in jeder zweiten Spalte den Rotkanal auf null.", ["bilder", "arrays", "schwer"]),
    "51_background_to_array_2": ("Berechnet aus den Pixelkoordinaten einen Farbverlauf für den roten und grünen Kanal.", ["bilder", "arrays", "schwer"]),
    "52_sunflower1": ("Durchläuft die Farbkanäle eines Sonnenblumenfotos und begrenzt skalierte Kanalwerte auf 255.", ["bilder", "arrays", "schwer"]),
    "52_sunflower2_brightness": ("Wandelt ein Sonnenblumenfoto mit dem Mittelwert der RGB-Kanäle in ein Graustufenbild um.", ["bilder", "farben", "mittel"]),
    "53_edge_detection": ("Wendet einen Kantendetektor auf ein Bild an und zeigt die Kanten.", ["bilder", "algorithmen", "schwer"]),
    "54_brightness": ("Berechnet für jeden Pixel eines Fotos die Helligkeit aus den drei RGB-Kanälen.", ["bilder", "farben", "mittel"]),
    "55_months1": ("Speichert Monatswerte in einer Liste und berechnet ihren Durchschnitt.", ["programmierung", "listen", "mittel"]),
    "56_diagram": ("Zeichnet ein Balkendiagramm aus einer Liste von Monatswerten.", ["grafik", "listen", "mittel"]),
    "57_collecting_circles": ("Klicke wandernde Kreise an. Grüne geben einen Punkt, rote ziehen ihn ab.", ["spiel", "maus", "mittel"]),
    "58_balls_and_links": ("Verbindet zwei Kreise mit einer Linie, deren Endpunkte in jedem Frame aktualisiert werden.", ["grafik", "klassen", "mittel"]),
    "rectangles": ("Zeichnet ein Rechteckraster ohne Umrandungen und berechnet ganzzahlige Grauwerte.", ["grafik", "leicht"]),
}


def gallery_submodules(manifest: dict) -> dict[str, str]:
    """Submodule des Gallery-Repositories: Pfad -> URL.

    Einzige Quelle für Gitlinks und .gitmodules; was hier nicht steht, gehört
    nicht in den Gallery-Baum.
    """
    return {
        "examples/" + spec.get("gallery_path", spec["path"]): spec["repo"].rstrip("/") + ".git"
        for spec in manifest["examples"]
    }


def gitmodules_text(manifest: dict) -> str:
    """Erzeugte .gitmodules; ohne Eintrag bricht `git clone --recurse-submodules` ab."""
    return "".join(
        f'[submodule "{path}"]\n\tpath = {path}\n\turl = {url}\n'
        for path, url in sorted(gallery_submodules(manifest).items())
    )


def gallery_entries(spec: dict, commit: str, sketch_paths=()) -> list[dict]:
    name = spec["repo"].rsplit("/", 1)[-1]
    entry = {
        "name": name,
        "title": spec["title"],
        "category": spec["category"],
        "path": "examples/" + spec.get("gallery_path", spec["path"]),
        "repo_url": spec["repo"] + ".git",
        "commit": commit,
        "license": spec["license"],
        "description": spec.get("description") or (
            f"Beispiel „{spec['title']}“ (Kategorie {spec['category']}) aus miniworlds_examples"
        ),
        "tags": list(spec.get("tags", [])),
    }
    if not spec.get("split_sketches"):
        return [entry]
    entries = []
    for path in sketch_paths:
        if "/" in path or not path.endswith(".py"):
            continue
        stem = Path(path).stem
        slug = re.sub(r"[^a-z0-9]+", "-", stem.lower()).strip("-")
        number = re.match(r"^(\d+)(?:_([a-z])(?=_))?(?=_|$)", stem)
        if number:
            order = (int(number[1]), number[2] or "", path)
        else:
            order = (float("inf"), "", path)
        label = stem[number.end():].removeprefix("_") if number else stem
        title = SKETCH_TITLES.get(stem, label.replace("_", " ").capitalize())
        if number and title:
            title = f"{number.group().replace('_', '')} · {title}"
        title = title or stem
        description, tags = SKETCH_INFO.get(stem, (f"Processing-Skizze „{title}“", []))
        entries.append((order, {
            **entry,
            "name": f"{name}-{slug}",
            "title": title,
            "description": description,
            "repo_path": path,
            "tags": ["objects_first", *tags],
        }))
    return [entry for _, entry in sorted(entries, key=lambda item: item[0])]


def add_learning(entries: list[dict], source_ref: str | None) -> None:
    filename = "scripts/learning.json"
    if source_ref:
        if not subprocess.check_output(["git", "ls-tree", source_ref, "--", filename], cwd=ROOT):
            return
        data = json.loads(subprocess.check_output(["git", "show", f"{source_ref}:{filename}"], cwd=ROOT))
    else:
        data = json.loads((ROOT / filename).read_text(encoding="utf-8"))
    by_name = {entry["name"].removeprefix("miniworlds-ex-"): entry for entry in entries}
    for name, entry in by_name.items():
        kind, control, *challenges = data["examples"][name]
        if len(challenges) != 3 or not all(text.strip() and len(text) <= 240 for text in challenges):
            raise ValueError(f"Invalid challenges: {name}")
        entry["learning"] = {"kind": kind, "control": control, "challenges": challenges}
    for trail, names in data["trails"].items():
        for step, name in enumerate(names, 1):
            learning = by_name[name]["learning"]
            if "trail" in learning:
                raise ValueError(f"Duplicate trail membership: {name}")
            learning.update(trail=trail, step=step)


COMPARE_FILE = "scripts/compare.json"
IDENT_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
DOTTED_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*(\.[A-Za-z_][A-Za-z0-9_]*)*$")


def _decorator_dotted(decorator: ast.expr) -> str:
    """@bird.register -> 'bird.register'; @bird.register() -> 'bird.register'."""
    if isinstance(decorator, ast.Call) and not decorator.args and not decorator.keywords:
        decorator = decorator.func
    return ast.unparse(decorator)


def _scoped_definitions(tree: ast.Module):
    """Yield (class_name_or_None, node) for every function and assignment.

    Descends into classes and control flow (the objects-first Flappy defines
    its pipe callbacks inside a for loop), but not into function bodies, so
    a nested helper can never make an anchor ambiguous.
    """
    stack = [(None, tree)]
    while stack:
        scope, node = stack.pop()
        for child in ast.iter_child_nodes(node):
            if isinstance(child, ast.ClassDef):
                stack.append((child.name, child))
            elif isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                yield scope, child
            elif isinstance(child, (ast.Assign, ast.AnnAssign)):
                yield scope, child
            elif isinstance(child, ast.Lambda):
                continue
            else:
                stack.append((scope, child))


def count_anchor_matches(code: str, anchor: dict) -> int:
    """Number of unique AST matches for a compare anchor (symbol + decorator/class)."""
    symbol = anchor["symbol"]
    klass = anchor.get("class")
    decorator = anchor.get("decorator")
    count = 0
    for scope, node in _scoped_definitions(ast.parse(code)):
        if klass is None:
            if scope is not None:
                continue
        elif scope != klass:
            continue
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if node.name != symbol:
                continue
            if decorator is not None and not any(
                _decorator_dotted(d) == decorator for d in node.decorator_list
            ):
                continue
        else:
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            if decorator is not None or not any(
                isinstance(t, ast.Name) and t.id == symbol for t in targets
            ):
                continue
        count += 1
    return count


def read_source_at_ref(rel_path: str, source_ref: str | None) -> str:
    if source_ref:
        return subprocess.check_output(
            ["git", "-C", str(ROOT), "show", f"{source_ref}:{rel_path}"], text=True
        )
    return (ROOT / rel_path).read_text(encoding="utf-8")


def resolve_compare_anchor(example_path: str, anchor: dict, source_ref: str | None) -> None:
    """Resolve one anchor against the example sources; exactly one match is required."""
    file = anchor["file"]
    parts = Path(file).parts
    if (
        not file.endswith(".py")
        or file.startswith("/")
        or "\\" in file
        or ".." in parts
        or ".git" in parts
        or not parts
    ):
        raise ValueError(f"Invalid anchor file: {file!r}")
    if not IDENT_RE.match(anchor["symbol"]):
        raise ValueError(f"Invalid anchor symbol: {anchor['symbol']!r}")
    if "class" in anchor and not IDENT_RE.match(anchor["class"]):
        raise ValueError(f"Invalid anchor class: {anchor['class']!r}")
    if "decorator" in anchor and not DOTTED_RE.match(anchor["decorator"]):
        raise ValueError(f"Invalid anchor decorator: {anchor['decorator']!r}")
    code = read_source_at_ref(f"{example_path}/{file}", source_ref)
    found = count_anchor_matches(code, anchor)
    if found != 1:
        raise ValueError(
            f"Anchor {anchor} in {example_path}/{file}: {found} matches, exactly 1 required"
        )


def compare_pairs(data: dict, manifest: dict, source_ref: str | None) -> list[dict]:
    """Validate compare.json content and resolve every anchor via AST."""
    specs = {spec["repo"].rsplit("/", 1)[-1]: spec for spec in manifest["examples"]}
    pairs = data.get("pairs")
    if not isinstance(pairs, list) or not pairs:
        raise ValueError("compare.json: pairs fehlt oder ist leer")
    seen_pairs: set[str] = set()
    out = []
    for pair in pairs:
        pid = pair.get("id")
        if not isinstance(pid, str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]{1,60}", pid) or pid in seen_pairs:
            raise ValueError(f"Ungültige oder doppelte Paar-ID: {pid!r}")
        seen_pairs.add(pid)
        entries = pair.get("entries")
        if not (
            isinstance(entries, list)
            and len(entries) == 2
            and len(set(entries)) == 2
            and all(name in specs for name in entries)
        ):
            raise ValueError(f"Paar {pid}: genau zwei bekannte Katalognamen erforderlich")
        categories = {specs[name]["category"] for name in entries}
        if categories != {"objects_first", "classes_first"}:
            raise ValueError(f"Paar {pid}: genau ein objects_first- und ein classes_first-Eintrag erforderlich")
        title = pair.get("title")
        if not isinstance(title, str) or not title.strip() or len(title) > 120:
            raise ValueError(f"Paar {pid}: ungültiger Titel")
        questions = pair.get("questions")
        if not isinstance(questions, list) or not questions:
            raise ValueError(f"Paar {pid}: questions fehlt oder ist leer")
        seen_q: set[str] = set()
        questions_out = []
        for question in questions:
            qid = question.get("id")
            if not isinstance(qid, str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]{1,80}", qid) or qid in seen_q:
                raise ValueError(f"Paar {pid}: ungültige oder doppelte Frage-ID {qid!r}")
            seen_q.add(qid)
            for field, limit in (("prompt", 240), ("task", 400), ("explanation", 1200)):
                text = question.get(field)
                if not isinstance(text, str) or not text.strip() or len(text) > limit:
                    raise ValueError(f"Paar {pid} Frage {qid}: {field} fehlt oder ist länger als {limit} Zeichen")
            sides = question.get("sides")
            if not isinstance(sides, dict) or set(sides) != set(entries):
                raise ValueError(f"Paar {pid} Frage {qid}: sides müssen genau beide Einträge abdecken")
            sides_out = {}
            for name, anchor in sides.items():
                if not isinstance(anchor, dict) or "file" not in anchor or "symbol" not in anchor:
                    raise ValueError(f"Paar {pid} Frage {qid}: Anker für {name} unvollständig")
                resolve_compare_anchor(specs[name]["path"], anchor, source_ref)
                sides_out[name] = {
                    key: anchor[key] for key in ("file", "symbol", "decorator", "class") if key in anchor
                }
            questions_out.append({
                "id": qid,
                "prompt": question["prompt"],
                "task": question["task"],
                "explanation": question["explanation"],
                "sides": sides_out,
            })
        out.append({"id": pid, "title": title, "entries": entries, "questions": questions_out})
    return out


def add_compare(catalog: dict, manifest: dict, source_ref: str | None) -> None:
    """Attach the versioned comparison format, resolving every anchor via AST."""
    filename = COMPARE_FILE
    if source_ref:
        if not subprocess.check_output(["git", "ls-tree", source_ref, "--", filename], cwd=ROOT):
            return
        data = json.loads(subprocess.check_output(["git", "show", f"{source_ref}:{filename}"], cwd=ROOT))
    else:
        data = json.loads((ROOT / filename).read_text(encoding="utf-8"))
    catalog["compare"] = compare_pairs(data, manifest, source_ref)


def gallery_json(manifest: dict, commits: dict[str, str], source_ref: str | None = None) -> str:
    """Build the catalog consumed by the gallery."""
    entries = []
    for spec in manifest["examples"]:
        paths = ()
        if spec.get("split_sketches"):
            if source_ref:
                paths = source_files_at_ref(spec, source_ref)
            else:
                paths = [path.name for path in (ROOT / spec["path"]).glob("*.py")]
        entries.extend(gallery_entries(spec, commits.get(spec["repo"], ""), paths))
    add_learning(entries, source_ref)
    catalog = {
        "generated_by": "scripts/split_examples.py",
        "source": manifest["source"],
        "source_commit": commits.get("source", ""),
        "examples": entries,
    }
    add_compare(catalog, manifest, source_ref)
    return json.dumps(catalog, indent=2, ensure_ascii=False) + "\n"


def source_sha() -> str:
    sha = os.environ.get("GITHUB_SHA")
    if sha:
        return sha
    return subprocess.check_output(
        ["git", "-C", str(ROOT), "rev-parse", "HEAD"], text=True
    ).strip()


def source_files_at_ref(spec: dict, ref: str) -> dict[str, bytes]:
    """Read an example from a git ref instead of the working tree.

    Used by --check so an open pull request can change the source without
    making the drift check fail: it compares against the last published tag.
    """
    listing = subprocess.check_output(
        ["git", "-C", str(ROOT), "ls-tree", "-r", "-z", "--name-only", f"{ref}:{spec['path']}"]
    )
    files: dict[str, bytes] = {}
    for name in os.fsdecode(listing).split("\0"):
        if not name:
            continue
        parts = Path(name).parts
        if any(part in SKIP_DIRS for part in parts) or Path(name).suffix in SKIP_SUFFIXES:
            continue
        files[name] = subprocess.check_output(
            ["git", "-C", str(ROOT), "show", f"{ref}:{spec['path']}/{name}"]
        )
    return files


def resolve_ref(ref: str) -> str:
    return subprocess.check_output(
        ["git", "-C", str(ROOT), "rev-parse", f"{ref}^{{commit}}"], text=True
    ).strip()


# ---------------------------------------------------------------------------
# GitHub API (stdlib only)
# ---------------------------------------------------------------------------

def api(method: str, url: str, payload: dict | None = None) -> dict:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "miniworlds-split-examples",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    data = None
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    request = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            body = response.read()
            return json.loads(body) if body else {}
    except urllib.error.HTTPError as error:
        detail = error.read().decode("utf-8", "replace")[:500]
        raise RuntimeError(f"{method} {url} failed ({error.code}): {detail}") from error


def repo_api(repo_url: str, suffix: str = "") -> str:
    owner_name = repo_url.rstrip("/").removeprefix("https://github.com/")
    return f"https://api.github.com/repos/{owner_name}{suffix}"


def remote_tree(repo_url: str, branch: str) -> dict[str, str]:
    url = repo_api(repo_url, f"/git/trees/{branch}?recursive=1")
    return {
        entry["path"]: entry["sha"]
        for entry in api("GET", url).get("tree", [])
        if entry["type"] in {"blob", "commit"}
    }


def remote_submodules(repo_url: str, branch: str) -> set[str]:
    """Gitlink paths in a repository (the gallery's example submodules)."""
    url = repo_api(repo_url, f"/git/trees/{branch}?recursive=1")
    return {
        entry["path"]
        for entry in api("GET", url).get("tree", [])
        if entry["type"] == "commit"
    }


def branch_head(repo_url: str, branch: str) -> tuple[str, str]:
    """Return (commit_sha, tree_sha) of a branch."""
    ref = api("GET", repo_api(repo_url, f"/git/ref/heads/{branch}"))
    commit_sha = ref["object"]["sha"]
    commit = api("GET", repo_api(repo_url, f"/git/commits/{commit_sha}"))
    return commit_sha, commit["tree"]["sha"]


def push_changes(
    repo_url: str,
    branch: str,
    changes: dict[str, list[str]],
    files: dict[str, bytes],
    message: str,
) -> str:
    """Create one commit with all generated changes; return the new commit SHA."""
    commit_sha, tree_sha = branch_head(repo_url, branch)
    entries = []
    for path in changes["added"] + changes["changed"]:
        blob = api(
            "POST",
            repo_api(repo_url, "/git/blobs"),
            {"content": base64.b64encode(files[path]).decode("ascii"), "encoding": "base64"},
        )
        entries.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    for path in changes["removed"]:
        entries.append({"path": path, "mode": "100644", "type": "blob", "sha": None})
    if not entries:
        return commit_sha
    tree = api(
        "POST",
        repo_api(repo_url, "/git/trees"),
        {"base_tree": tree_sha, "tree": entries},
    )
    new_commit = api(
        "POST",
        repo_api(repo_url, "/git/commits"),
        {"message": message, "parents": [commit_sha], "tree": tree["sha"]},
    )
    api(
        "PATCH",
        repo_api(repo_url, f"/git/refs/heads/{branch}"),
        {"sha": new_commit["sha"], "force": False},
    )
    return new_commit["sha"]


def publish_gallery(manifest: dict, commits: dict[str, str], catalog: str) -> None:
    """Update gallery.json, .gitmodules and the pinned submodule commits in the gallery repo."""
    gallery = manifest["gallery"]
    changes = _gallery_diff(gallery, manifest, commits, catalog)
    if not (changes["pinned"] or changes["catalog"] or changes["gitmodules"]):
        print("gallery: unchanged")
        return
    entries = []
    for path, sha in changes["pinned"].items():
        entries.append({"path": path, "mode": "160000", "type": "commit", "sha": sha})
    blobs = []
    if changes["catalog"]:
        blobs.append(("gallery.json", catalog))
    if changes["gitmodules"]:
        blobs.append((".gitmodules", changes["modules"]))
    for path, text in blobs:
        blob = api(
            "POST",
            repo_api(gallery, "/git/blobs"),
            {"content": base64.b64encode(text.encode("utf-8")).decode("ascii"),
             "encoding": "base64"},
        )
        entries.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    commit_sha, tree_sha = branch_head(gallery, GALLERY_BRANCH)
    tree = api("POST", repo_api(gallery, "/git/trees"),
               {"base_tree": tree_sha, "tree": entries})
    commit = api("POST", repo_api(gallery, "/git/commits"),
                 {"message": "chore: sync example pins from miniworlds_examples",
                  "parents": [commit_sha], "tree": tree["sha"]})
    api("PATCH", repo_api(gallery, f"/git/refs/heads/{GALLERY_BRANCH}"),
        {"sha": commit["sha"], "force": False})
    print(f"gallery: updated {len(entries)} entries")


def _gallery_diff(
    gallery: str, manifest: dict, commits: dict[str, str], catalog: str
) -> dict[str, object]:
    remote = remote_tree(gallery, GALLERY_BRANCH)
    catalog_blob = git_blob_sha(catalog.encode("utf-8"))
    modules = gitmodules_text(manifest)
    pinned = {}
    expected = set(gallery_submodules(manifest))
    for spec in manifest["examples"]:
        path = "examples/" + spec.get("gallery_path", spec["path"])
        if remote.get(path) != commits[spec["repo"]]:
            pinned[path] = commits[spec["repo"]]
    for path in remote_submodules(gallery, GALLERY_BRANCH) - expected:
        pinned[path] = None
    return {
        "catalog": remote.get("gallery.json") != catalog_blob,
        "gitmodules": remote.get(".gitmodules") != git_blob_sha(modules.encode("utf-8")),
        "modules": modules,
        "pinned": pinned,
    }


def gallery_gitmodules_drift(manifest: dict) -> bool:
    """True, wenn die .gitmodules im Gallery-Repository vom Manifest abweicht.

    ``--check`` prüft das mit, damit eine fehlende Zuordnung vor dem Publish-Tag
    auffällt: ein Gitlink ohne .gitmodules-Eintrag bricht jeden rekursiven Klon
    des Gallery-Repositories ab.
    """
    return remote_tree(manifest["gallery"], GALLERY_BRANCH).get(".gitmodules") != git_blob_sha(
        gitmodules_text(manifest).encode("utf-8")
    )


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="verify remote repos (default)")
    mode.add_argument("--publish", action="store_true", help="push generated repos")
    parser.add_argument("--update-gallery", action="store_true",
                        help="also update gallery.json and submodule pins (implies --publish)")
    parser.add_argument("--gallery-json", type=Path,
                        help="local catalog file to check or write")
    parser.add_argument("--dry-run", action="store_true",
                        help="with --publish: show changes without writing")
    parser.add_argument("--source-ref", metavar="REF",
                        help="generate from a git ref (e.g. the last published tag) "
                             "instead of the working tree")
    args = parser.parse_args()

    manifest = manifest_at_ref(args.source_ref) if args.source_ref else load_manifest()
    sha = resolve_ref(args.source_ref) if args.source_ref else source_sha()
    publishing = args.publish or args.update_gallery
    drift = False
    commits: dict[str, str] = {}

    for spec in manifest["examples"]:
        spec = dict(spec, source=manifest["source"])
        source_files = source_files_at_ref(spec, args.source_ref) if args.source_ref else None
        files = generated_files(spec, sha, source_files)
        expected = expected_tree(files)
        remote = remote_tree(spec["repo"], EXAMPLE_BRANCH)
        changes = tree_diff(expected, remote)
        label = spec["path"]
        if not any(changes.values()):
            print(f"ok       {label}")
        elif publishing and not args.dry_run:
            commit = push_changes(
                spec["repo"], EXAMPLE_BRANCH, changes, files,
                f"chore: sync {label} from {sha[:7]}",
            )
            commits[spec["repo"]] = commit
            print(f"updated  {label} -> {commit[:7]}")
        elif (
            set(changes["added"]) <= {"README.md", "LICENSE.md"}
            and not changes["changed"]
            and not changes["removed"]
        ):
            # Repositories mirrored before the generator existed: only the
            # generated headers are missing. Not drift until the first publish.
            print(f"baseline {label} (generated headers not published yet)")
        else:
            drift = True
            counts = ", ".join(f"{kind}={len(paths)}" for kind, paths in changes.items() if paths)
            print(f"drift    {label} ({counts})")

    if publishing or args.gallery_json:
        for spec in manifest["examples"]:
            commits.setdefault(spec["repo"], branch_head(spec["repo"], EXAMPLE_BRANCH)[0])
    catalog = gallery_json(manifest, {**commits, "source": sha}, args.source_ref)

    if publishing and not args.dry_run:
        if args.update_gallery:
            publish_gallery(manifest, commits, catalog)
        if args.gallery_json:
            args.gallery_json.write_text(catalog, encoding="utf-8")
            print(f"wrote {args.gallery_json}")
    elif args.gallery_json and args.gallery_json.exists():
        if args.gallery_json.read_text(encoding="utf-8") != catalog:
            drift = True
            print(f"drift    {args.gallery_json} differs from generated catalog")

    if not publishing and gallery_gitmodules_drift(manifest):
        drift = True
        print("drift    gallery .gitmodules differs from the manifest")

    if drift:
        print("\nDrift detected. Run: python3 scripts/split_examples.py --publish")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

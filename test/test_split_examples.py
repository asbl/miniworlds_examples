"""Tests for the generator that keeps the example repositories in sync."""

import base64
import importlib.util
import json
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "split_examples.py"


def _load_script():
    spec = importlib.util.spec_from_file_location("split_examples", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_manifest_is_valid_and_complete():
    split = _load_script()
    manifest = split.load_manifest()
    assert len(manifest["examples"]) == 23
    assert len({item["repo"] for item in manifest["examples"]}) == 23
    for item in manifest["examples"]:
        assert item["category"] in {"classes_first", "objects_first", "processing"}
        assert (ROOT / item["path"]).is_dir()


def test_git_blob_sha_matches_git():
    split = _load_script()
    data = b"hello miniworlds\n"
    expected = subprocess.check_output(
        ["git", "hash-object", "--stdin"], input=data, text=False
    ).decode().strip()
    assert split.git_blob_sha(data) == expected


def test_generated_files_contain_readme_license_and_sources():
    split = _load_script()
    spec = {
        "path": "classes_first/crazy_machines",
        "repo": "https://github.com/asbl/miniworlds-ex-classes-first-crazy-machines",
        "category": "classes_first",
        "title": "crazy machines",
        "license": "siehe LICENSE.md im Repo",
        "source": "https://github.com/asbl/miniworlds_examples",
    }
    files = split.generated_files(spec, "abc123")
    assert "main.py" in files
    assert "project.toml" in files
    assert "classes/ObjectFactory.py" in files
    assert "README.md" in files
    assert "LICENSE.md" in files
    readme = files["README.md"].decode("utf-8")
    assert "nicht direkt bearbeiten" in readme
    assert "abc123" in readme
    assert files["LICENSE.md"] == (ROOT / "LICENSE.md").read_bytes()
    assert not any(name.endswith(".pyc") for name in files)


def test_source_files_at_ref_reads_tracked_files():
    split = _load_script()
    spec = {
        "path": "classes_first/crazy_machines",
        "repo": "https://github.com/asbl/miniworlds-ex-classes-first-crazy-machines",
        "category": "classes_first",
        "title": "crazy machines",
        "license": "siehe LICENSE.md im Repo",
        "source": "https://github.com/asbl/miniworlds_examples",
    }
    from_ref = split.source_files_at_ref(spec, "HEAD")
    assert from_ref
    assert not any(path.endswith((".pyc", ".pyo")) for path in from_ref)
    assert not any("__pycache__" in Path(path).parts for path in from_ref)
    for path, data in from_ref.items():
        tracked = subprocess.check_output(
            ["git", "-C", str(ROOT), "show", f"HEAD:{spec['path']}/{path}"]
        )
        assert tracked == data, path


def test_manifest_at_ref_reads_titles_from_ref():
    split = _load_script()
    committed = json.loads(
        subprocess.check_output(["git", "-C", str(ROOT), "show", "HEAD:examples.json"])
    )
    assert split.manifest_at_ref("HEAD") == committed


def test_tree_diff_detects_added_changed_and_removed():
    split = _load_script()
    expected = {"a.txt": "1", "b.txt": "2", "c.txt": "3"}
    remote = {"a.txt": "1", "b.txt": "old", "gone.txt": "9"}
    assert split.tree_diff(expected, remote) == {
        "added": ["c.txt"],
        "changed": ["b.txt"],
        "removed": ["gone.txt"],
    }


def test_gallery_catalog_is_complete():
    split = _load_script()
    manifest = split.load_manifest()
    commits = {item["repo"]: "0" * 40 for item in manifest["examples"]}
    catalog = json.loads(split.gallery_json(manifest, {**commits, "source": "abc123"}))
    assert catalog["generated_by"] == "scripts/split_examples.py"
    assert catalog["source_commit"] == "abc123"
    sketches = {file.name for file in (ROOT / "processing").glob("*.py")}
    processing = [item for item in catalog["examples"] if item["category"] == "processing"]
    assert {item["repo_path"] for item in processing} == sketches
    assert all("objects_first" in item["tags"] for item in processing)
    assert len({item["name"] for item in processing}) == len(processing)
    assert len(catalog["examples"]) == 22 + len(sketches)
    for item in catalog["examples"]:
        assert item["license"] in {"MIT", "CC-BY-NC-4.0"}
        assert item["description"]
        assert not item["description"].startswith(("Beispiel „", "Processing-Skizze „"))
        assert len({"leicht", "mittel", "schwer"}.intersection(item["tags"])) == 1
        learning = item["learning"]
        assert learning["control"] in {"maus", "tastatur", "beide", "keine"}
        assert learning["kind"] in {"spiel", "simulation", "zeichnung", "grundlagen"}
        assert len(set(learning["challenges"])) == 3
    steps = sorted((item["learning"]["step"], item["name"]) for item in catalog["examples"]
                   if item["learning"].get("trail") == "Vom Hindernis zum Spiel")
    assert [step for step, name in steps] == [1, 2, 3, 4, 5]
    assert steps[-1][1] == "miniworlds-ex-classes-first-flappy"
    first = catalog["examples"][0]
    assert first["name"] == "miniworlds-ex-classes-first-angry"
    assert first["title"] == "Angry Birds"
    assert first["path"] == "examples/classes_first/angry"
    assert first["repo_url"].endswith(".git")
    assert first["commit"] == "0" * 40


def test_processing_titles_keep_initial_letters_and_number_suffixes():
    split = _load_script()
    spec = next(item for item in split.load_manifest()["examples"] if item.get("split_sketches"))
    entries = split.gallery_entries(spec, "0" * 40, [
        "01.py", "04_circle.py", "34_c_flappy3.py", "34_b_flappy2.py", "34_flappy1.py",
        "37_for_loop_nested.py",
        "41_flight and persecution.py", "rectangles.py",
    ])
    assert [entry["title"] for entry in entries] == [
        "01 · Erste Welt", "04 · Circle",
        "34 · Flappy – Teil 1", "34b · Flappy – Teil 2", "34c · Flappy – Teil 3",
        "37 · For loop nested",
        "41 · Flight and persecution", "Rectangles",
    ]
    assert [entry["name"] for entry in entries[2:5]] == [
        "miniworlds-ex-processing-34-flappy1",
        "miniworlds-ex-processing-34-b-flappy2",
        "miniworlds-ex-processing-34-c-flappy3",
    ]


def test_every_catalog_example_has_a_preview():
    split = _load_script()
    for item in split.load_manifest()["examples"]:
        root = ROOT / item["path"]
        if item.get("split_sketches"):
            covers = [root / "covers" / sketch.with_suffix(".png").name for sketch in root.glob("*.py")]
        else:
            covers = [root / "cover.png"]
        for cover in covers:
            assert cover.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"), cover


def test_gallery_diff_removes_submodules_of_removed_examples():
    split = _load_script()
    repo = "https://github.com/asbl/miniworlds-ex-classes-first-angry"
    manifest = split.load_manifest()
    manifest["examples"] = [{"path": "classes_first/angry", "repo": repo}]
    tree = {
        "tree": [
            {"path": "examples/classes_first/angry", "type": "commit", "sha": "a" * 40},
            {"path": "examples/snippets/snippets", "type": "commit", "sha": "b" * 40},
            {"path": "examples/pyodide/pyodide", "type": "commit", "sha": "d" * 40},
            {"path": "examples/old/old", "type": "commit", "sha": "e" * 40},
            {"path": "gallery.json", "type": "blob", "sha": "c" * 40},
        ]
    }
    split.api = lambda method, url, payload=None: tree
    diff = split._gallery_diff("https://github.com/asbl/miniworlds_gallery", manifest,
                               {repo: "a" * 40}, "catalog")
    assert diff["pinned"] == {
        "examples/old/old": None,
        "examples/pyodide/pyodide": None,
        "examples/snippets/snippets": None,
    }


def test_gitmodules_text_covers_every_example():
    split = _load_script()
    manifest = split.load_manifest()
    text = split.gitmodules_text(manifest)
    submodules = split.gallery_submodules(manifest)
    assert text.count("[submodule ") == len(submodules)
    assert set(submodules) == {"examples/" + item.get("gallery_path", item["path"])
                               for item in manifest["examples"]}
    assert '[submodule "examples/classes_first/angry"]\n\tpath = examples/classes_first/angry\n' in text
    assert "url = https://github.com/asbl/miniworlds-ex-classes-first-angry.git" in text
    # geteilte Repositories bekommen genau einen Eintrag, nicht einen pro Skizze
    assert text.count('"examples/processing/processing"') == 1


def test_gallery_diff_detects_missing_gitmodules():
    split = _load_script()
    manifest = split.load_manifest()
    manifest["examples"] = [{"path": "classes_first/angry",
                            "repo": "https://github.com/asbl/miniworlds-ex-classes-first-angry"}]
    pinned = {"path": "examples/classes_first/angry", "type": "commit", "sha": "a" * 40}
    catalog = {"path": "gallery.json", "type": "blob", "sha": split.git_blob_sha(b"catalog")}
    modules = split.gitmodules_text(manifest)

    def diff_for(tree):
        split.api = lambda method, url, payload=None: {"tree": tree}
        return split._gallery_diff("https://github.com/asbl/miniworlds_gallery", manifest,
                                   {manifest["examples"][0]["repo"]: "a" * 40}, "catalog")

    missing = diff_for([pinned, catalog])
    assert missing["gitmodules"] is True
    assert missing["modules"] == modules
    in_sync = diff_for([pinned, catalog,
                        {"path": ".gitmodules", "type": "blob",
                         "sha": split.git_blob_sha(modules.encode("utf-8"))}])
    assert in_sync["gitmodules"] is False


def test_publish_gallery_writes_gitmodules_with_the_pins():
    split = _load_script()
    repo = "https://github.com/asbl/miniworlds-ex-classes-first-angry"
    manifest = split.load_manifest()
    manifest["examples"] = [{"path": "classes_first/angry", "repo": repo}]
    manifest["gallery"] = "https://github.com/asbl/miniworlds_gallery"
    tree = {"tree": [
        {"path": "examples/classes_first/angry", "type": "commit", "sha": "b" * 40},
        {"path": "gallery.json", "type": "blob", "sha": "c" * 40},
    ]}
    calls = []

    def fake_api(method, url, payload=None):
        calls.append((method, url, payload))
        if "/git/trees/" in url:
            return tree
        if url.endswith("/git/ref/heads/main"):
            return {"object": {"sha": "d" * 40}}
        if "/git/commits/" in url:
            return {"tree": {"sha": "e" * 40}}
        if url.endswith("/git/blobs"):
            return {"sha": "f" * 40}
        return {"sha": "1" * 40}

    split.api = fake_api
    split.publish_gallery(manifest, {repo: "a" * 40}, "{}")
    tree_payload = next(payload for method, url, payload in calls if url.endswith("/git/trees"))
    modes = {entry["path"]: entry["mode"] for entry in tree_payload["tree"]}
    assert modes[".gitmodules"] == "100644"
    assert modes["examples/classes_first/angry"] == "160000"
    blob_paths = [payload for method, url, payload in calls if url.endswith("/git/blobs")]
    decoded = [base64.b64decode(blob["content"]).decode("utf-8") for blob in blob_paths]
    assert split.gitmodules_text(manifest) in decoded



def test_compare_json_anchors_resolve_uniquely():
    split = _load_script()
    data = json.loads((ROOT / "scripts/compare.json").read_text(encoding="utf-8"))
    manifest = split.load_manifest()
    specs = {spec["repo"].rsplit("/", 1)[-1]: spec for spec in manifest["examples"]}
    assert data["pairs"], "compare.json needs at least one pair"
    for pair in data["pairs"]:
        assert len(pair["entries"]) == 2
        for question in pair["questions"]:
            for name, anchor in question["sides"].items():
                code = (ROOT / specs[name]["path"] / anchor["file"]).read_text(encoding="utf-8")
                assert split.count_anchor_matches(code, anchor) == 1, (pair["id"], question["id"], name)


def test_compare_anchors_resolve_at_ref():
    split = _load_script()
    data = json.loads((ROOT / "scripts/compare.json").read_text(encoding="utf-8"))
    manifest = split.manifest_at_ref("HEAD")
    specs = {spec["repo"].rsplit("/", 1)[-1]: spec for spec in manifest["examples"]}
    for pair in data["pairs"]:
        for question in pair["questions"]:
            for name, anchor in question["sides"].items():
                code = split.read_source_at_ref(f"{specs[name]['path']}/{anchor['file']}", "HEAD")
                assert split.count_anchor_matches(code, anchor) == 1, (pair["id"], question["id"], name)


def test_ambiguous_or_missing_anchor_is_rejected():
    split = _load_script()
    code = (
        "@bird.register\n"
        "def on_key_down_space(self):\n"
        "    pass\n"
        "@bird.register\n"
        "def on_key_down_space(self):\n"
        "    pass\n"
    )
    assert split.count_anchor_matches(code, {"symbol": "on_key_down_space", "decorator": "bird.register"}) == 2
    assert split.count_anchor_matches(code, {"symbol": "fehlt"}) == 0
    # Gleicher Symbolname, anderer Decorator: eindeutig
    other = code + "@world.register\ndef on_key_down_space(self):\n    pass\n"
    assert split.count_anchor_matches(other, {"symbol": "on_key_down_space", "decorator": "bird.register"}) == 2
    assert split.count_anchor_matches(
        "class Bird:\n    def on_key_down_space(self):\n        pass\n",
        {"symbol": "on_key_down_space", "class": "Bird"},
    ) == 1
    # Klassenanker zählt Modul-Funktion nicht mit
    assert split.count_anchor_matches(
        "def on_key_down_space(self):\n    pass\n",
        {"symbol": "on_key_down_space", "class": "Bird"},
    ) == 0
    # Zuweisungsanker: nur Name-Targets, keine Attribute
    assert split.count_anchor_matches(
        "bird = Actor()\nbird.position = (1, 2)\n", {"symbol": "bird"}
    ) == 1


def test_gallery_json_contains_compare_without_source_text():
    split = _load_script()
    manifest = split.load_manifest()
    commits = {item["repo"]: "0" * 40 for item in manifest["examples"]}
    raw = split.gallery_json(manifest, {**commits, "source": "abc123"})
    catalog = json.loads(raw)
    assert "compare" in catalog
    flappy = next(pair for pair in catalog["compare"] if pair["id"] == "flappy")
    assert flappy["entries"] == ["miniworlds-ex-objects-first-flappy", "miniworlds-ex-classes-first-flappy"]
    assert [q["id"] for q in flappy["questions"]] == ["flappy-leertaste", "flappy-objekterzeugung", "flappy-kollision"]
    for question in flappy["questions"]:
        assert set(question["sides"]) == set(flappy["entries"])
        for anchor in question["sides"].values():
            assert set(anchor) <= {"file", "symbol", "decorator", "class"}
    # Keine Quelltextkopien im Vergleichsteil des Katalogs (Erklärungstexte dürfen Bezeichner nennen)
    compare_raw = json.dumps(catalog["compare"], ensure_ascii=False)
    assert "def on_key_down_space" not in compare_raw
    assert "self.physics.velocity_y = - 200" not in compare_raw


def test_compare_pairs_rejects_bad_input():
    import copy
    split = _load_script()
    manifest = split.load_manifest()
    good = json.loads((ROOT / "scripts/compare.json").read_text(encoding="utf-8"))
    pairs = split.compare_pairs(good, manifest, None)
    assert pairs[0]["id"] == "flappy"
    # Zwei objects_first-Einträge: Kategorie-Regel verletzt
    bad = copy.deepcopy(good)
    bad["pairs"][0]["entries"] = ["miniworlds-ex-objects-first-flappy", "miniworlds-ex-objects-first-asteroids"]
    with pytest.raises(ValueError):
        split.compare_pairs(bad, manifest, None)
    # Unbekannter Katalogname
    bad = copy.deepcopy(good)
    bad["pairs"][0]["entries"] = ["miniworlds-ex-objects-first-flappy", "miniworlds-ex-gibt-es-nicht"]
    with pytest.raises(ValueError):
        split.compare_pairs(bad, manifest, None)
    # Doppelte Paar-ID
    bad = copy.deepcopy(good)
    bad["pairs"].append(copy.deepcopy(bad["pairs"][0]))
    with pytest.raises(ValueError):
        split.compare_pairs(bad, manifest, None)
    # Anker mit falschem Symbol wird beim Auflösen abgelehnt
    bad = copy.deepcopy(good)
    bad["pairs"][0]["questions"][0]["sides"]["miniworlds-ex-objects-first-flappy"]["symbol"] = "gibt_es_nicht"
    with pytest.raises(ValueError):
        split.compare_pairs(bad, manifest, None)
    # Unsicherer Dateipfad
    bad = copy.deepcopy(good)
    bad["pairs"][0]["questions"][0]["sides"]["miniworlds-ex-objects-first-flappy"]["file"] = "../examples.json"
    with pytest.raises(ValueError):
        split.compare_pairs(bad, manifest, None)
    # sides deckt nicht beide Einträge ab
    bad = copy.deepcopy(good)
    del bad["pairs"][0]["questions"][0]["sides"]["miniworlds-ex-classes-first-flappy"]
    with pytest.raises(ValueError):
        split.compare_pairs(bad, manifest, None)

"""Tests for the generator that keeps the example repositories in sync."""

import importlib.util
import json
import subprocess
from pathlib import Path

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
    assert len(manifest["examples"]) == 21
    assert len({item["repo"] for item in manifest["examples"]}) == 21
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
    assert len(catalog["examples"]) == 20 + len(sketches)
    for item in catalog["examples"]:
        assert item["license"] in {"MIT", "CC-BY-NC-4.0"}
        assert item["description"]
        assert not item["description"].startswith(("Beispiel „", "Processing-Skizze „"))
        assert len({"leicht", "mittel", "schwer"}.intersection(item["tags"])) == 1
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
        "01.py", "04_circle.py", "34_b_flappy2.py", "37_for_loop_nested.py",
        "41_flight and persecution.py", "rectangles.py",
    ])
    assert [entry["title"] for entry in entries] == [
        "01 · Erste Welt", "04 · Circle", "34b · Flappy2", "37 · For loop nested",
        "41 · Flight and persecution", "Rectangles",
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
    assert diff["pinned"] == {"examples/old/old": None}

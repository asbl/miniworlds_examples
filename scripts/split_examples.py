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
    "43_rangle": "Zahlenfolgen mit range",
}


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
        "description": f"Beispiel „{spec['title']}“ (Kategorie {spec['category']}) aus miniworlds_examples",
    }
    if not spec.get("split_sketches"):
        return [entry]
    entries = []
    for path in sorted(sketch_paths):
        if "/" in path or not path.endswith(".py"):
            continue
        stem = Path(path).stem
        slug = re.sub(r"[^a-z0-9]+", "-", stem.lower()).strip("-")
        title = SKETCH_TITLES.get(stem) or re.sub(r"^\d+(?:_[a-z]_?|_)", "", stem).replace("_", " ").capitalize()
        number = re.match(r"^\d+(?:_[a-z](?=_))?", stem)
        title = f"{number.group().replace('_', '')} · {title}" if number else title
        entries.append({
            **entry,
            "name": f"{name}-{slug}",
            "title": title,
            "description": f"Processing-Beispiel „{title}“",
            "repo_path": path,
            "tags": ["objects_first"],
        })
    return entries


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
    catalog = {
        "generated_by": "scripts/split_examples.py",
        "source": manifest["source"],
        "source_commit": commits.get("source", ""),
        "examples": entries,
    }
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
    """Update gallery.json and the pinned submodule commits in the gallery repo."""
    gallery = manifest["gallery"]
    changes = _gallery_diff(gallery, manifest, commits, catalog)
    if not any(changes.values()):
        print("gallery: unchanged")
        return
    entries = []
    for path, sha in changes["pinned"].items():
        entries.append({"path": path, "mode": "160000", "type": "commit", "sha": sha})
    if changes["catalog"]:
        blob = api(
            "POST",
            repo_api(gallery, "/git/blobs"),
            {"content": base64.b64encode(catalog.encode("utf-8")).decode("ascii"),
             "encoding": "base64"},
        )
        entries.append({"path": "gallery.json", "mode": "100644", "type": "blob",
                        "sha": blob["sha"]})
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
    pinned = {}
    expected = {"examples/" + spec.get("gallery_path", spec["path"]) for spec in manifest["examples"]}
    for spec in manifest["examples"]:
        path = "examples/" + spec.get("gallery_path", spec["path"])
        if remote.get(path) != commits[spec["repo"]]:
            pinned[path] = commits[spec["repo"]]
    # Examples removed from the manifest must not stay in the gallery.
    for path in remote_submodules(gallery, GALLERY_BRANCH) - expected:
        pinned[path] = None
    return {
        "catalog": remote.get("gallery.json") != catalog_blob,
        "pinned": pinned,
    }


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

    if drift:
        print("\nDrift detected. Run: python3 scripts/split_examples.py --publish")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

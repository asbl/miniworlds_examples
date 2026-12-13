# Miniworlds Examples

This repository is the **single source of truth** for all miniworlds examples.
Edit examples here — never edit a `miniworlds-ex-*` repository directly.

## How the examples are published

Each example directory is mirrored into its own repository
(`asbl/miniworlds-ex-…`) by [`scripts/split_examples.py`](scripts/split_examples.py).
The [`examples.json`](examples.json) manifest is the only place where a source
directory is mapped to a repository URL, category, title and license.

[`asbl/miniworlds_gallery`](https://github.com/asbl/miniworlds_gallery) consumes
those repositories as Git submodules under `examples/<category>/<name>` and
publishes `gallery.json` plus the generated `.gitmodules`. The gallery pins
commits; it is a consumer, not a second source of code.

Every generated repository receives:

- all files of the source example directory (including images and local license files),
- a generated `README.md` that points back to the exact source commit,
- `LICENSE.md` copied from this repository.

## Workflow

1. Change an example here and open a pull request.
2. `.github/workflows/check.yml` runs the integrity tests and detects drift
   between this repository and the generated repositories.
3. After merging, create a tag `v*` (for example `v2026.11.1`).
4. `.github/workflows/publish.yml` then pushes the generated repositories and
   updates `gallery.json` plus the submodule pins in `miniworlds_gallery`.

The publish workflow needs a repository secret `EXAMPLES_TOKEN`: a personal
access token with `repo` scope for the `asbl` account, because `GITHUB_TOKEN`
cannot write to other repositories.

## Local commands

```sh
python3 scripts/split_examples.py --check                       # detect drift
python3 scripts/split_examples.py --check --source-ref v2026.11.29  # as CI does: against a tag
python3 scripts/split_examples.py --check --gallery-json gallery.json
python3 scripts/split_examples.py --publish --dry-run           # preview changes
python3 scripts/split_examples.py --publish                     # sync repositories
python3 scripts/split_examples.py --publish --update-gallery    # also update the gallery
```

`--check` needs network access to the GitHub API (a token is recommended to
avoid the unauthenticated rate limit). `--publish` requires `GH_TOKEN`.

## Editor-Projektformat

Die Beispiele in `classes_first` sind Projekte im Format des
[miniworlds_editor](https://github.com/asbl/miniworlds-editor): `project.toml`
mit `entry = "main.py"`, eine `main.py` als Einstieg und eine Klasse pro Datei
unter `classes/<Name>.py`. Dadurch erkennt der Editor das Beispiel als Projekt
und öffnet direkt die Klassenansicht mit dem UML-Diagramm. Das Diagramm wird
statisch aus den Top-Level-Klassen aller `.py`-Dateien erzeugt; Klassen, die von
öffentlichen miniworlds-Klassen wie `World` oder `Actor` erben, erhalten die
passende Stereotyp-Beschriftung. `requirements.txt` und Medien bleiben erhalten
und werden unverändert mit dem Beispiel veröffentlicht. Der Editor und die
Galerie lesen `requirements.txt` und installieren die Pakete über micropip in
Pyodide (bei `miniworlds_physics` zusätzlich `cffi` für pymunk), sodass auch
die Physik-Beispiele im Browser laufen.
Jede Python-Datei unter `processing/` ist ein eigenes Objects-First-Beispiel.
Der Kataloggenerator veröffentlicht dafür einzelne Einträge in der Kategorie
Processing. Im Editor öffnet jede Skizze als eigenes Projekt mit `main.py`.

Ein `cover.png` im Beispielverzeichnis wird als Vorschaubild verwendet.
Processing-Skizzen erhalten ihr Vorschaubild aus `processing/covers/`, mit
demselben Dateinamen wie die Skizze und der Endung `.png`.

## Lernmaterial für die Galerie

`scripts/learning.json` ordnet jedem Katalognamen ohne `miniworlds-ex-` unter
`examples` eine Liste `[Art, Bedienung, Aufgabe leicht, Aufgabe mittel, Aufgabe schwer]`
zu. Arten: `spiel`, `simulation`, `zeichnung`, `grundlagen`. Bedienung: `maus`,
`tastatur`, `beide`, `keine`. Die Aufgaben sollen am konkreten Beispiel umsetzbar
sein und jeweils höchstens 240 Zeichen umfassen. Unter `trails` steht je Lernpfad
eine geordnete Liste dieser Namen. Ein Beispiel gehört höchstens einem Pfad an.

`python3 -m pytest -q test/test_split_examples.py` prüft die Zuordnung.
Erst ein Release-Tag veröffentlicht die Metadaten. Anschließend den Abgleich
im Lehrerbereich der Galerie bestätigen. Frühere Tags ohne Lernmaterial lassen
sich weiterhin mit `--check --source-ref` prüfen.

## Programmierstile vergleichen

`scripts/compare.json` pflegt die Vergleichspaare (Objects First gegen Classes
First). Ein Paar hat eine stabile ID und genau zwei Katalognamen (einer pro
Kategorie). Pro Frage gibt es eine stabile ID, Leitfrage, Aufgabe und
Erklärung; pro Seite einen Anker aus `file` (relativ zum Beispielverzeichnis),
`symbol` und optional `decorator` oder `class`. Der Generator löst jeden Anker
per Python-AST gegen den gewählten Release auf und bricht ab, wenn ein Anker
fehlt oder mehrdeutig ist. Der Katalog enthält nur die Anker, nie Quelltext;
das Schema und die Prüfung liegen in `miniworlds_gallery`
(`schema/gallery.schema.json`, `scripts/validate_catalog.py`).

## Finding the examples on GitHub

GitHub does not support folders for repositories, so the 23 example repositories
are grouped with topics:

- `miniworlds-example` — all examples: <https://github.com/topics/miniworlds-example>
- `miniworlds-classes-first`, `miniworlds-objects-first`, `miniworlds-processing`
  — one topic per category.

`miniworlds_gallery` carries `miniworlds-gallery` and `miniworlds-examples`.

## Code and media licenses

See [ASSET_LICENSES.md](ASSET_LICENSES.md) for third-party media, noncommercial exceptions and the CC0 audio examples. The software license does not override those separate terms.

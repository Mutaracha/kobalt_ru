#!/usr/bin/env python3
"""Prepare and collect the diagnostic FB2-to-EPUB Kobo prototype.

This is deliberately not an FB2 publication provider. The native C++ probe
exports an independent converter fixture; the Kobo evaluation package opens
that EPUB and runs device-only checks. Production FB2 layers 050--080,
``fb2-split`` and the beta12 fallback are not part of this artifact.
"""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import zipfile


ROOT = Path(__file__).resolve().parents[3]
BOOK = "tests/fixtures/kobalt-benchmark.kepub.epub"
CATALOG = "tools/eval/scenarios.json"
PACKAGE = "build/kobo-qt5-eval/Kobalt-nickel-qt5-eval.zip"
ARTIFACT_NAME = "Kobalt-ru-rc1-fb2-prototype-qt5-eval-UNVERIFIED.zip"
PACKAGED_BOOK = "kobalt-eval/kobalt-benchmark.kepub.epub"
SCENARIO_CATALOG = ".adds/kobalt/scenarios/scenarios.json"
BUILD_INFO = ".adds/kobalt/scenarios/build.json"
DEVICE_SCENARIOS = (
    "check.fb2.device.open",
    "check.fb2.device.paging",
    "check.fb2.device.toc",
    "check.fb2.device.notes",
)
REQUIRED_EXPORTS = {
    "mimetype",
    "META-INF/container.xml",
    "book.opf",
    "toc.ncx",
    "index00001.xhtml",
    "index00002.xhtml",
    "index00003.xhtml",
    "footnotes.xhtml",
    "images/cover.png",
}
PRODUCTION_FB2_LAYERS = {
    "050-fb2-engine-core",
    "060-fb2-binary-access",
    "070-fb2-gate-telemetry",
    "080-fb2-optimizations",
}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read_exports(exported):
    """Read a converter export without allowing paths outside that directory."""
    exported = Path(exported)
    if not exported.is_dir():
        raise ValueError("Converter export directory does not exist: " + str(exported))
    files = {}
    for path in exported.rglob("*"):
        if not path.is_file():
            continue
        name = path.relative_to(exported).as_posix()
        if name.startswith("/") or ".." in Path(name).parts:
            raise ValueError("Unsafe converter export path: " + name)
        files[name] = path.read_bytes()
    missing = REQUIRED_EXPORTS - set(files)
    if missing:
        raise ValueError("Converter export is incomplete: " + ", ".join(sorted(missing)))
    if files["mimetype"] != b"application/epub+zip":
        raise ValueError("The converter export has an invalid EPUB mimetype")
    chapter = files["index00002.xhtml"]
    if b">long note</a>" not in chapter:
        raise ValueError("The device note-link label is missing from the chapter")
    if b"Prototype device page 36" not in chapter:
        raise ValueError("The device page-turn fixture is incomplete")
    if files["footnotes.xhtml"].count(b'id="note-one"') != 1:
        raise ValueError("The notes fixture must contain one note-one target")
    if files["toc.ncx"].count(b"<navPoint") < 5:
        raise ValueError("The chapter scenario needs at least five navigation entries")
    return files


def write_epub(files, destination):
    """Write a small standards-compliant ZIP, with mimetype first and stored."""
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_name(destination.name + ".tmp")
    try:
        with zipfile.ZipFile(temporary, "w") as archive:
            archive.writestr("mimetype", files["mimetype"], compress_type=zipfile.ZIP_STORED)
            for name in sorted(files):
                if name == "mimetype":
                    continue
                archive.writestr(name, files[name], compress_type=zipfile.ZIP_DEFLATED)
        os.replace(temporary, destination)
    finally:
        if temporary.exists():
            temporary.unlink()
    return digest(destination.read_bytes())


def _check_scenario(template, identifier):
    scenario = copy.deepcopy(template)
    scenario["id"] = identifier
    scenario["book"] = "benchmark"
    scenario["kind"] = "check"
    scenario["opt_in"] = True
    scenario["repeat"] = 1
    scenario.pop("sample", None)
    return scenario


def device_scenarios(catalog):
    """Reuse RC1's checked UI steps, but give them a separate diagnostic ID."""
    templates = {entry.get("id"): entry for entry in catalog.get("scenarios", [])}
    for source_id in ("check.page-turns", "check.chapters"):
        if source_id not in templates:
            raise ValueError("RC1 scenario template is missing: " + source_id)

    opening = {
        "id": DEVICE_SCENARIOS[0],
        "kind": "check",
        "opt_in": True,
        "repeat": 1,
        "book": "benchmark",
        "setup": [{"settle": True}],
        "steps": [
            {"remember": "start"},
            {"widget": "readingPage", "property": "visible", "is": True,
             "check": "The diagnostic EPUB opened"},
            {"close": True},
            {"event": "book-close"},
            {"open": "benchmark"},
            {"settle": True},
            {"expect": "position", "same_as": "start",
             "check": "The same diagnostic EPUB reopened at its saved position"},
        ],
        "teardown": [{"settle": True}],
    }
    paging = _check_scenario(templates["check.page-turns"], DEVICE_SCENARIOS[1])
    toc = _check_scenario(templates["check.chapters"], DEVICE_SCENARIOS[2])
    # The converter has an introduction, two main chapters, a nested section,
    # and two notes. chapter3 is the second main chapter, not a note.
    for step in toc.get("steps", []):
        if step.get("visible") == "chapter4":
            step["visible"] = "chapter3"
        if step.get("press") == "chapter4":
            step["press"] = "chapter3"

    # The link panel is a real UI path: hold the link, open its preview, then
    # follow both the note and its generated backlink. The position snapshots
    # are taken after locateLink has turned to the relevant page.
    notes = {
        "id": DEVICE_SCENARIOS[3],
        "kind": "check",
        "opt_in": True,
        "repeat": 1,
        "book": "benchmark",
        # Link lookup is page-local. The preceding TOC scenario leaves the
        # reader in Second chapter; open First & foremost before holding the
        # note link instead of weakening the link/backlink checks.
        "setup": [
            {"close": True},
            {"event": "book-close"},
            {"open": "benchmark"},
            {"settle": True},
            {"press": "readingPage", "unless": "navigationChapters"},
            {"visible": "navigationChapters"},
            {"press": "navigationChapters"},
            {"visible": "chapter1"},
            {"press": "chapter1"},
            {"hidden": "contents"},
            {"settle": True},
        ],
        "steps": [
            {"hold": {"link": "long note"}},
            {"visible": "selectionLink"},
            {"remember": "reference"},
            {"press": "selectionLink"},
            {"widget": "linkPanel", "property": "visible", "is": True,
             "check": "The note preview opened"},
            {"press": "linkOpen"},
            {"settle": True},
            {"expect": "position", "not_as": "reference",
             "check": "The note link navigated to the note"},
            {"hold": {"link": "1"}},
            {"visible": "selectionLink"},
            {"remember": "note"},
            {"press": "selectionLink"},
            {"widget": "linkPanel", "property": "visible", "is": True,
             "check": "The backlink preview opened"},
            {"press": "linkOpen"},
            {"settle": True},
            {"expect": "position", "not_as": "note",
             "check": "The note backlink navigated away from the note"},
        ],
        "teardown": [
            {"press": "linkClose", "if": "linkPanel"},
            {"press": "readingPage", "if": "readingMenuControlsTop"},
            {"settle": True},
        ],
    }
    return [opening, paging, toc, notes]


def prepare_device_inputs(source, exported):
    """Replace only the disposable export's benchmark book and scenario catalog."""
    source = Path(source)
    files = read_exports(exported)
    book = source / BOOK
    book_sha = write_epub(files, book)
    catalog_path = source / CATALOG
    original = json.loads(catalog_path.read_text())
    scenarios = device_scenarios(original)
    catalog = {
        "schema": 1,
        "kind": "kobalt-scenarios",
        "success_title": "FB2 device prototype finished",
        "failure_title": "FB2 device prototype failed",
        "checks": True,
        "books": {
            "benchmark": {"file": BOOK, "sha256": book_sha, "package": True},
        },
        "scenarios": scenarios,
    }
    catalog_path.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n")
    return {
        "book": str(book),
        "sha256": book_sha,
        "scenarios": [entry["id"] for entry in scenarios],
    }


def inspect_device_archive(package, commit):
    """Check the diagnostic contents independently of the normal RC1 collector."""
    package = Path(package)
    with zipfile.ZipFile(package) as archive:
        names = set(archive.namelist())
        required = {
            PACKAGED_BOOK,
            SCENARIO_CATALOG,
            BUILD_INFO,
            ".adds/kobalt/diagnostics-enabled",
            ".adds/kobalt/dictionaries/validation-dictionary/kobalt-validation.ifo",
            ".adds/kobalt/dictionaries/validation-dictionary/kobalt-validation.idx",
            ".adds/kobalt/dictionaries/validation-dictionary/kobalt-validation.dict",
        }
        missing = required - names
        if missing:
            raise ValueError("Device prototype package is incomplete: " + ", ".join(sorted(missing)))
        if any(name.lower().endswith(".fb2") for name in names):
            raise ValueError("The diagnostic EPUB package must not contain a raw FB2 provider fixture")
        build = json.loads(archive.read(BUILD_INFO))
        if build.get("commit") != commit or build.get("modified") is not False:
            raise ValueError("Device prototype source identity does not match the CI commit")
        catalog = json.loads(archive.read(SCENARIO_CATALOG))
        benchmark = catalog.get("books", {}).get("benchmark", {})
        if benchmark.get("file") != BOOK or benchmark.get("package") is not True:
            raise ValueError("The device catalog does not package its benchmark EPUB")
        book_bytes = archive.read(PACKAGED_BOOK)
        if digest(book_bytes) != benchmark.get("sha256"):
            raise ValueError("The packaged EPUB digest differs from the device catalog")
        actual = {entry.get("id") for entry in catalog.get("scenarios", [])}
        expected = set(DEVICE_SCENARIOS)
        if actual != expected:
            raise ValueError("Unexpected device scenario set: " + ", ".join(sorted(actual)))
        if any(entry.get("kind") != "check" for entry in catalog.get("scenarios", [])):
            raise ValueError("Device prototype scenarios must remain separate check scenarios")
        return {
            "book_sha256": digest(book_bytes),
            "scenarios": sorted(actual),
        }


def collect_device_package(source, destination):
    """Validate the ARM evaluation ZIP and write an explicit device handoff."""
    source = Path(source)
    destination = Path(destination)
    if destination.exists():
        raise ValueError("Refusing to overwrite device prototype destination: " + str(destination))
    provenance = json.loads((source / "series-provenance.json").read_text())
    commit = provenance.get("commit", "")
    planned = set(provenance.get("planned", []))
    layers = set(provenance.get("layers", []))
    if not PRODUCTION_FB2_LAYERS <= planned or PRODUCTION_FB2_LAYERS & layers:
        raise ValueError("Production FB2 layers are not in the expected planned-only state")

    # Reuse the RC1 ZIP/bootstrap/manifest validation, then add the eval-only
    # checks above. This does not turn the diagnostic package into acceptance.
    sys.path.insert(0, str(ROOT / "platforms" / "rc1"))
    from collect_candidate import validate

    package = source / PACKAGE
    if not package.is_file():
        raise ValueError("Kobo evaluation package was not built: " + str(package))
    validate(package, commit)
    observed = inspect_device_archive(package, commit)

    destination.mkdir(parents=True)
    artifact = destination / ARTIFACT_NAME
    shutil.copyfile(package, artifact)
    artifact_sha = digest(artifact.read_bytes())
    (destination / "SHA256SUMS").write_text(
        artifact_sha + "  " + ARTIFACT_NAME + "\n"
        + observed["book_sha256"] + "  inside ZIP: " + PACKAGED_BOOK + "\n"
    )
    (destination / "series-provenance.json").write_bytes(
        (source / "series-provenance.json").read_bytes()
    )
    metadata = {
        "artifact": ARTIFACT_NAME,
        "sha256": artifact_sha,
        "source_commit": commit,
        "upstream": provenance.get("upstream"),
        "book_sha256": observed["book_sha256"],
        "scenarios": observed["scenarios"],
        "scope": "diagnostic FB2-to-EPUB converter output; not raw FB2 production support",
        "section_7_acceptance": "separate gate; not evaluated by this artifact",
        "physical_device_validation": "unverified",
    }
    (destination / "device-prototype.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n"
    )
    (destination / "INSTALL-RU.txt").write_text(
        """ДИАГНОСТИЧЕСКИЙ ПРОТОТИП FB2 → EPUB для Kobo Qt5.
Это НЕ production FB2, не raw-FB2 провайдер и не приёмка §7.
Пакет содержит EPUB, полученный независимым diagnostic converter,
и сценарии check.fb2.device.*. Слои 050–080, fb2-split и beta12 fallback не включены.
CI собрал и проверил ZIP, но физическое устройство ещё не проверено.

Установка: закройте Kobalt, сохраните резервную копию .adds/kobalt и .kobo.
Распакуйте полный ZIP в корень Kobo с объединением папок; не заменяйте целиком
.adds/kobalt или .kobo. Не распаковывайте KoboRoot.tgz вручную.
Извлеките устройство безопасно и дождитесь перезагрузки.
Откройте «★ Kobalt Benchmark» в Kobalt и дождитесь результата сценариев.
Отчёты: .adds/kobalt/diagnostics/validation-report.json и scenarios.jsonl.
После проверки верните обычный package и удалите evaluation-файлы по инструкции RC1.
""",
        encoding="utf-8",
    )
    print(str(artifact))
    print("sha256=" + artifact_sha)
    print("device=UNVERIFIED; section7=separate; raw-fb2=not-included")
    return artifact


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    prepare = commands.add_parser("prepare", help="export EPUB and device scenarios")
    prepare.add_argument("--source", type=Path, required=True)
    prepare.add_argument("--export", type=Path, required=True, dest="exported")
    collect = commands.add_parser("collect", help="validate and collect the Kobo evaluation ZIP")
    collect.add_argument("--source", type=Path, required=True)
    collect.add_argument("--destination", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "prepare":
        result = prepare_device_inputs(args.source, args.exported)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        collect_device_package(args.source, args.destination)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Prepare and inspect a pristine-upstream native-FB2 Kobo device package.

The source checkout must be upstream ``edee35ea`` (the RC2 candidate selected
for this check).  No RC1 patch is applied.  The only overlay is test data:
``tools/eval/scenarios.json`` is rewritten and one raw FB2 fixture is added.
Reader, engine, host, build and dependency sources remain upstream files.

The scenario player on Kobo can reopen only the book which the user opened
first.  The catalog therefore marks ``fb2check`` as ``current`` and uses the
``check.fb2`` filter.  Open that book from Kobalt Library; do not open the
benchmark EPUB for this run.

This program does not claim a physical-device result.  ``collect`` copies the
built evaluation ZIP and writes an explicit UNVERIFIED handoff.
"""

import argparse
import base64
import copy
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import zipfile
import zlib

UPSTREAM = "https://github.com/nicoverbruggen/kobalt.git"
UPSTREAM_COMMIT = "edee35ea0a8f05c58142e8e13504a76998857685"
KOBUILD_VERSION = "1.0.0-rc.2"
KOBUILD_COMMIT = "e50c8853ff601d84a32d40fa75f553b0829612f2"
BOOK = "tests/fixtures/fb2-device-check.fb2"
CATALOG = "tools/eval/scenarios.json"
PACKAGE = "build/kobo-qt5-eval/Kobalt-nickel-qt5-eval.zip"
PACKAGED_BOOK = "kobalt-eval/fb2-device-check.fb2"
SCENARIO_CATALOG = ".adds/kobalt/scenarios/scenarios.json"
BUILD_INFO = ".adds/kobalt/scenarios/build.json"
BOOK_KEY = "fb2check"
ARTIFACT_NAME = "Kobalt-upstream-rc2-native-fb2-qt5-eval-DEVICE-UNVERIFIED.zip"
DEVICE_SCENARIOS = (
    "check.fb2.open",
    "check.fb2.paging",
    "check.fb2.toc",
    "check.fb2.notes",
)
NATIVE_FILES = (
    "src/publication/fiction_book.cpp",
    "src/publication/fiction_chapters.cpp",
    "src/publication/whole_book_memory.cpp",
)
RC1_ONLY_FILES = (
    "src/publication/fb2_epub.cpp",
    "src/publication/fb2_unit_index.cpp",
)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def _git(source, *args):
    return subprocess.run(
        ["git", "-C", str(source), *args],
        check=True,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    ).stdout.strip()


def _chunk(kind, data):
    return (struct.pack(">I", len(data)) + kind + data
            + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))


def cover_png():
    """Return a small, deterministic RGB PNG for the FB2 cover binary."""
    width, height = 96, 128
    rows = []
    for y in range(height):
        row = bytearray((0,))  # PNG filter type: None
        for x in range(width):
            row.extend((24 + (x * 3) % 160, 48 + (y * 2) % 150,
                        120 + ((x + y) * 5) % 120))
        rows.append(bytes(row))
    header = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", header)
            + _chunk(b"IDAT", zlib.compress(b"".join(rows), 9))
            + _chunk(b"IEND", b""))


def _filler(prefix, count):
    return "".join(
        f"<p>{prefix} paragraph {index}: a plain running-text paragraph with "
        f"enough length to paginate on the device screen.</p>\n"
        for index in range(1, count + 1)
    )


def build_fixture():
    """Return a deterministic raw FictionBook in windows-1251 encoding."""
    encoded_cover = base64.b64encode(cover_png()).decode("ascii")
    text = (
        '<?xml version="1.0" encoding="windows-1251"?>\n'
        '<FictionBook xmlns="http://www.gribuser.ru/xml/fictionbook/2.0" '
        'xmlns:l="http://www.w3.org/1999/xlink">\n'
        "<description><title-info>\n"
        "<author><first-name>Пётр</first-name><last-name>Проверяющий</last-name></author>\n"
        "<book-title>Проверка нативного FB2</book-title><lang>ru</lang>\n"
        '<coverpage><image l:href="#cover.png"/></coverpage>\n'
        "</title-info>"
        "<document-info><id>native-fb2-device-checks-001</id></document-info></description>\n"
        "<body><title><p>Введение</p></title>\n"
        '<section id="chapter-one"><title><p>Первая глава</p></title>\n'
        '<p id="opening">Открывающий абзац нативной FB2 книги для '
        "проверки на устройстве.</p>\n"
        '<p>Прочтите <a l:href="#note-one" type="note">long note</a> и '
        "продолжайте чтение.</p>\n"
        '<image id="figure-one" l:href="#cover.png" alt="Обложка"/>\n'
        + _filler("Chapter one filler", 220)
        + '<section id="nested-one"><title><p>Вложенный раздел</p></title>\n'
        "<p>Nested searchable text inside the first chapter.</p>\n"
        "</section>\n</section>\n"
        '<section id="chapter-two"><title><p>Вторая глава</p></title>\n'
        + _filler("Chapter two filler", 90)
        + "</section>\n"
        '<section id="chapter-three"><title><p>Третья глава</p></title>\n'
        + _filler("Chapter three filler", 90)
        + "</section>\n"
        '<section id="chapter-four"><title><p>Четвёртая глава</p></title>\n'
        + _filler("Chapter four filler", 90)
        + "</section>\n</body>\n"
        '<body name="notes"><title><p>Примечания</p></title>\n'
        '<section id="note-one"><title><p>1</p></title>'
        "<p>Текст проверочной сноски с достаточной длиной для панели "
        "предпросмотра ссылки на устройстве.</p></section>\n"
        "</body>\n"
        f'<binary id="cover.png" content-type="image/png">{encoded_cover}</binary>\n'
        "</FictionBook>\n"
    )
    return text.encode("cp1251")


def _retarget(value, key=None):
    if isinstance(value, dict):
        return {name: _retarget(item, name) for name, item in value.items()}
    if isinstance(value, list):
        return [_retarget(item) for item in value]
    if key in {"open", "book"} and value in {"benchmark", "notes"}:
        return BOOK_KEY
    return value


def _open_targets(value):
    if isinstance(value, dict):
        for key, item in value.items():
            if key == "open":
                yield item
            yield from _open_targets(item)
    elif isinstance(value, list):
        for item in value:
            yield from _open_targets(item)


def _check_scenario(template, identifier):
    scenario = _retarget(copy.deepcopy(template))
    scenario["id"] = identifier
    scenario["book"] = BOOK_KEY
    scenario["kind"] = "check"
    scenario["opt_in"] = True
    scenario["repeat"] = 1
    scenario.pop("sample", None)
    return scenario


def device_scenarios(catalog):
    """Adapt only upstream check scenarios to the raw native-FB2 book."""
    templates = {entry.get("id"): entry for entry in catalog.get("scenarios", [])}
    required = {"check.page-turns", "check.chapters", "check.footnote"}
    missing = required - set(templates)
    if missing:
        raise ValueError("Upstream scenario templates are missing: " + ", ".join(sorted(missing)))

    opening = {
        "id": DEVICE_SCENARIOS[0],
        "kind": "check",
        "opt_in": True,
        "repeat": 1,
        "book": BOOK_KEY,
        "setup": [{"settle": True}],
        "steps": [
            {"remember": "start"},
            {"widget": "readingPage", "property": "visible", "is": True,
             "check": "The native FB2 book opened"},
            {"close": True},
            {"event": "book-close"},
            {"open": BOOK_KEY},
            {"settle": True},
            {"expect": "position", "same_as": "start",
             "check": "The same FB2 book reopened at its saved position"},
        ],
        "teardown": [{"settle": True}],
    }
    paging = _check_scenario(templates["check.page-turns"], DEVICE_SCENARIOS[1])
    toc = _check_scenario(templates["check.chapters"], DEVICE_SCENARIOS[2])

    # Start on chapter1, where the fixture puts its typed note link.  The
    # upstream footnote scenario then supplies the actual hold/preview checks.
    notes = _check_scenario(templates["check.footnote"], DEVICE_SCENARIOS[3])
    notes["setup"] = [
        {"close": True},
        {"event": "book-close"},
        {"open": BOOK_KEY},
        {"settle": True},
        {"press": "readingPage", "unless": "navigationChapters"},
        {"visible": "navigationChapters"},
        {"press": "navigationChapters"},
        {"visible": "chapter1"},
        {"press": "chapter1"},
        {"hidden": "contents"},
        {"settle": True},
    ]
    return [opening, paging, toc, notes]


def _check_clean_upstream(source):
    if not (source / ".git").exists():
        raise ValueError("The upstream source must be a Git checkout: " + str(source))
    head = _git(source, "rev-parse", "HEAD")
    if head != UPSTREAM_COMMIT:
        raise ValueError(f"Expected upstream {UPSTREAM_COMMIT}, found {head}")
    if _git(source, "status", "--porcelain"):
        raise ValueError("The upstream checkout is not clean before the test-only overlay")
    for name in NATIVE_FILES:
        if not (source / name).is_file():
            raise ValueError("Missing upstream native-FB2 implementation: " + name)
    for name in RC1_ONLY_FILES:
        if (source / name).exists():
            raise ValueError("RC1-only FB2 implementation must not be present: " + name)


def verify_overlay(source):
    """Prove that no tracked source other than the test catalog changed."""
    source = Path(source)
    changed = set(_git(source, "diff", "--name-only", UPSTREAM_COMMIT).splitlines())
    untracked = set(_git(source, "ls-files", "--others", "--exclude-standard").splitlines())
    if changed != {CATALOG}:
        raise ValueError("Unexpected tracked source changes: " + ", ".join(sorted(changed)))
    if untracked != {BOOK}:
        raise ValueError("Unexpected untracked source files: " + ", ".join(sorted(untracked)))
    _git(source, "diff", "--check", UPSTREAM_COMMIT)
    for name in NATIVE_FILES:
        if not (source / name).is_file():
            raise ValueError("Native FB2 file disappeared: " + name)
    for name in RC1_ONLY_FILES:
        if (source / name).exists():
            raise ValueError("RC1-only FB2 file appeared: " + name)
    return {"tracked_overlay": sorted(changed), "new_test_files": sorted(untracked)}


def prepare_device_inputs(source):
    """Add the raw FB2 fixture and scenario catalog to a clean upstream tree."""
    source = Path(source).resolve()
    _check_clean_upstream(source)
    fixture = build_fixture()
    book = source / BOOK
    book.parent.mkdir(parents=True, exist_ok=True)
    book.write_bytes(fixture)
    book_sha = digest(fixture)

    catalog_path = source / CATALOG
    original = json.loads(catalog_path.read_text(encoding="utf-8"))
    scenarios = device_scenarios(original)
    if any(target == "benchmark" for scenario in scenarios
           for target in _open_targets(scenario)):
        raise ValueError("An FB2 scenario still tries to open the benchmark book")
    benchmark = original.get("books", {}).get("benchmark", {})
    benchmark_file = benchmark.get("file", "")
    benchmark_path = source / benchmark_file if benchmark_file else None
    if (benchmark.get("package") is not True or benchmark_path is None
            or not benchmark_path.is_file()
            or digest(benchmark_path.read_bytes()) != benchmark.get("sha256")):
        raise ValueError("Upstream benchmark book is missing or has the wrong digest")
    catalog = {
        "schema": 1,
        "kind": "kobalt-scenarios",
        "success_title": "Native FB2 device checks finished",
        "failure_title": "Native FB2 device checks failed",
        "filter": "check.fb2",
        "checks": False,
        "books": {
            "benchmark": {
                "file": benchmark_file,
                "sha256": benchmark["sha256"],
                "package": True,
            },
            BOOK_KEY: {
                "file": BOOK,
                "sha256": book_sha,
                "package": True,
                "current": True,
            },
        },
        "scenarios": scenarios,
    }
    catalog_path.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n",
                            encoding="utf-8")
    overlay = verify_overlay(source)
    return {
        "upstream": UPSTREAM,
        "source_commit": UPSTREAM_COMMIT,
        "kobuild": {"version": KOBUILD_VERSION, "commit": KOBUILD_COMMIT},
        "book": str(book),
        "sha256": book_sha,
        "scenarios": [entry["id"] for entry in scenarios],
        "overlay": overlay,
        "physical_device_validation": "unverified",
    }


def _cover_from_fb2(data):
    match = re.search(
        br'<binary[^>]+id=["\']cover\.png["\'][^>]*>(.*?)</binary>', data, re.DOTALL)
    if not match:
        raise ValueError("The FB2 fixture has no cover binary")
    encoded = re.sub(br"\s+", b"", match.group(1))
    png = base64.b64decode(encoded, validate=True)
    if not png.startswith(b"\x89PNG\r\n\x1a\n") or png[12:16] != b"IHDR":
        raise ValueError("The FB2 cover is not a valid PNG stream")
    return png


def inspect_device_archive(package, commit=UPSTREAM_COMMIT):
    """Validate the evaluation archive and its native-FB2 test inputs."""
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
            "kobalt-eval/kobalt-benchmark.kepub.epub",
        }
        missing = required - names
        if missing:
            raise ValueError("Evaluation package is incomplete: " + ", ".join(sorted(missing)))
        build = json.loads(archive.read(BUILD_INFO))
        if not str(build.get("commit", "")).startswith(commit[:7]):
            raise ValueError("Package source identity does not match upstream: " + repr(build))
        # The catalog and fixture are deliberately an overlay, so modified=ON
        # is expected and is recorded rather than hidden.
        if build.get("modified") is not True:
            raise ValueError("Package does not record the test-only overlay as modified")
        catalog = json.loads(archive.read(SCENARIO_CATALOG))
        if catalog.get("filter") != "check.fb2" or catalog.get("checks") is not False:
            raise ValueError("The package does not use the FB2 current-book filter")
        book = catalog.get("books", {}).get(BOOK_KEY, {})
        if book.get("file") != BOOK or book.get("package") is not True \
                or book.get("current") is not True:
            raise ValueError("The package catalog does not package the current FB2 book")
        book_bytes = archive.read(PACKAGED_BOOK)
        if book_bytes != build_fixture() or digest(book_bytes) != book.get("sha256"):
            raise ValueError("The packaged FB2 differs from the deterministic fixture")
        _cover_from_fb2(book_bytes)
        if b'encoding="windows-1251"' not in book_bytes or b"long note" not in book_bytes:
            raise ValueError("The packaged FB2 lost its encoding or note-link fixture")
        actual = {entry.get("id") for entry in catalog.get("scenarios", [])}
        if actual != set(DEVICE_SCENARIOS):
            raise ValueError("Unexpected device scenario set: " + ", ".join(sorted(actual)))
        if any(entry.get("kind") != "check" or entry.get("book") != BOOK_KEY
               for entry in catalog.get("scenarios", [])):
            raise ValueError("Every FB2 scenario must target the raw FB2 book")
        if any(target == "benchmark" for entry in catalog.get("scenarios", [])
               for target in _open_targets(entry)):
            raise ValueError("An FB2 scenario still opens the benchmark book")
        return {
            "book_sha256": digest(book_bytes),
            "scenarios": sorted(actual),
            "source_commit": commit,
            "package_build": build,
        }


def collect_device_package(source, destination):
    """Copy a built ZIP and write provenance plus an explicit device handoff."""
    source = Path(source).resolve()
    destination = Path(destination).resolve()
    verify_overlay(source)
    if destination.exists():
        raise ValueError("Refusing to overwrite device handoff: " + str(destination))
    package = source / PACKAGE
    if not package.is_file():
        raise ValueError("Kobo evaluation package was not built: " + str(package))
    observed = inspect_device_archive(package)
    destination.mkdir(parents=True)
    artifact = destination / ARTIFACT_NAME
    shutil.copyfile(package, artifact)
    artifact_sha = digest(artifact.read_bytes())
    (destination / "fb2-device-check.fb2").write_bytes(build_fixture())
    (destination / "SHA256SUMS").write_text(
        artifact_sha + "  " + ARTIFACT_NAME + "\n"
        + observed["book_sha256"] + "  inside ZIP: " + PACKAGED_BOOK + "\n",
        encoding="utf-8")
    metadata = {
        "artifact": ARTIFACT_NAME,
        "sha256": artifact_sha,
        "source_commit": UPSTREAM_COMMIT,
        "upstream": UPSTREAM,
        "kobuild": {"version": KOBUILD_VERSION, "commit": KOBUILD_COMMIT},
        "native_fb2": True,
        "fork_layers": [],
        "test_overlay": ["tools/eval/scenarios.json", BOOK],
        "book_sha256": observed["book_sha256"],
        "scenarios": observed["scenarios"],
        "target": "Kobo firmware 4 / Qt5 evaluation",
        "physical_device_validation": "unverified",
    }
    (destination / "rc2-native-fb2.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (destination / "INSTALL.txt").write_text(
        """НАТИВНЫЙ FB2 / UPSTREAM RC2-CANDIDATE / KOBO QT5

Исходник: upstream develop @ edee35ea0a8f05c58142e8e13504a76998857685.
Это кандидат, не официальный тег Kobalt RC2. SDK: kobuild 1.0.0-rc.2.
RC1 layers не применялись. В исходниках reader/engine/host/build изменений нет;
test-only overlay добавляет только raw FB2 и scenario catalog.

Физическое устройство ещё НЕ проверено. CI проверяет ZIP и upstream FB2 tests,
но не заменяет device-прогон.

Установка:
1. Закройте Kobalt, сохраните резервные копии .adds/kobalt и .kobo.
2. Распакуйте полный evaluation ZIP в корень Kobo с объединением папок.
   Не заменяйте целиком .adds/kobalt или .kobo и не распаковывайте KoboRoot.tgz.
3. Безопасно извлеките устройство и дождитесь перезагрузки.

Запуск:
1. Откройте книгу «Проверка нативного FB2» из Kobalt Library (папка kobalt-eval).
   НЕ открывайте ★ Kobalt Benchmark: он запускает другой сценарий.
2. Сценарии check.fb2.* запустятся автоматически после открытия raw FB2.
3. Дождитесь уведомления и не трогайте устройство во время прогона.
4. Соберите .adds/kobalt/diagnostics/validation-report.json и scenarios.jsonl.

Сценарии: open/reopen, paging, chapters, note preview. Ожидаемый результат:
открывается кириллица и обложка, листаются страницы, работает оглавление,
открывается превью сноски. Любое skipped/fail в отчёте — результат проверки,
а не автоматически успешная приёмка.

После проверки верните обычный package и удалите evaluation-файлы по инструкции upstream.
""", encoding="utf-8")
    print(str(artifact))
    print("sha256=" + artifact_sha)
    print("device=UNVERIFIED; native-fb2=upstream-edee35ea; fork-layers=0")
    return artifact


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    prepare = commands.add_parser("prepare")
    prepare.add_argument("--source", required=True)
    inspect = commands.add_parser("inspect")
    inspect.add_argument("--package", required=True)
    inspect.add_argument("--commit", default=UPSTREAM_COMMIT)
    collect = commands.add_parser("collect")
    collect.add_argument("--source", required=True)
    collect.add_argument("--destination", required=True)
    args = parser.parse_args()
    if args.command == "prepare":
        result = prepare_device_inputs(args.source)
    elif args.command == "inspect":
        result = inspect_device_archive(args.package, args.commit)
    else:
        result = collect_device_package(args.source, args.destination)
        return
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

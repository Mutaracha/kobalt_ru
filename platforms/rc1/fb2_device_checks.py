#!/usr/bin/env python3
"""Prepare and collect the RC1 production-FB2 Kobo device checks.

This is the production counterpart of platforms/rc1/spike/device_prototype.py:
the spike workflow packaged a diagnostic EPUB from a throwaway converter,
while this one packages a raw FB2 book that the canonical series layers
050--110 open through the production FB2 provider. The CI build validates the
package; running the check scenarios on physical hardware is device
acceptance and is not claimed by the build.

Launch model (upstream scenario player on Kobo): the host can only reopen
the book the user opened first, via a copy of its opening request, and the
default "checks" run refuses to start unless that book is the benchmark
EPUB (pairedBook). The FB2 checks therefore run like upstream's
"opened/current" book measurements instead: the catalog carries a
``filter`` (which also turns the benchmark gate off) and the FB2 entry is
marked ``current``. The user opens fb2-device-check.fb2 from the Kobalt
library (folder scan resolves it through the production provider); the
scenarios then start by themselves. Opening ★ Kobalt Benchmark instead
starts nothing for FB2 -- it opens the benchmark EPUB, by design.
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

ROOT = Path(__file__).resolve().parents[2]
BOOK = "tests/fixtures/fb2-device-check.fb2"
CATALOG = "tools/eval/scenarios.json"
PACKAGE = "build/kobo-qt5-eval/Kobalt-nickel-qt5-eval.zip"
ARTIFACT_NAME = "Kobalt-ru-rc1-fb2-device-checks-qt5-eval-UNVERIFIED.zip"
PACKAGED_BOOK = "kobalt-eval/fb2-device-check.fb2"
SCENARIO_CATALOG = ".adds/kobalt/scenarios/scenarios.json"
BUILD_INFO = ".adds/kobalt/scenarios/build.json"
BOOK_KEY = "fb2check"
# The converter renders an FB2 note reference with its numeric label; the
# source caption ("long note" in the fixture) is not present in generated XHTML.
NOTE_LINK_LABEL = "1"
DEVICE_SCENARIOS = (
    "check.fb2.open",
    "check.fb2.paging",
    "check.fb2.toc",
    "check.fb2.notes",
)
FB2_LAYER_IDS = {
    "050-fb2-epub-provider",
    "060-fb2-unit-index",
    "070-fb2-indexed-provider",
    "080-fb2-robustness",
    "090-fb2-structure",
    "100-fb2-float-footnotes",
    "110-fb2-kobo-routing",
}
COVER_PNG_BASE64 = (
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAAC0lEQVR4nGNgAAAfDgF/"
    "NTwP2wAAAABJRU5ErkJggg=="
)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def _filler(prefix, count):
    return "".join(
        f"<p>{prefix} paragraph {index}: a plain running-text paragraph with "
        f"enough length to paginate on the device screen.</p>\n"
        for index in range(1, count + 1)
    )


def build_fixture():
    """Return the deterministic scenario book bytes (windows-1251).

    The declaration and the actual bytes agree on a legacy encoding, so the
    device checks exercise the production decoder on Cyrillic text as well as
    the note link, the cover binary, nested sections and paging depth.
    """
    text = (
        '<?xml version="1.0" encoding="windows-1251"?>\n'
        '<FictionBook xmlns="http://www.gribuser.ru/xml/fictionbook/2.0" '
        'xmlns:l="http://www.w3.org/1999/xlink">\n'
        "<description><title-info>\n"
        "<author><first-name>Пётр</first-name><last-name>Проверяющий</last-name></author>\n"
        "<book-title>Проверочные сценарии FB2</book-title><lang>ru</lang>\n"
        '<coverpage><image l:href="#cover.png"/></coverpage>\n'
        "</title-info>"
        "<document-info><id>fb2-device-checks-001</id></document-info></description>\n"
        "<body><title><p>Введение</p></title>\n"
        '<section id="chapter-one"><title><p>Первая глава</p></title>\n'
        '<p id="opening">Открывающий абзац production FB2 книги для '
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
        f'<binary id="cover.png" content-type="image/png">{COVER_PNG_BASE64}</binary>\n'
        "</FictionBook>\n"
    )
    return text.encode("cp1251")


def _retarget_benchmark_book(value, key=None):
    """Retarget inherited template book references without changing labels."""
    if isinstance(value, dict):
        return {
            name: _retarget_benchmark_book(item, name)
            for name, item in value.items()
        }
    if isinstance(value, list):
        return [_retarget_benchmark_book(item) for item in value]
    if key in {"open", "book"} and value == "benchmark":
        return BOOK_KEY
    return value


def _open_targets(value):
    """Yield every inherited open target, including nested step lists."""
    if isinstance(value, dict):
        for key, item in value.items():
            if key == "open":
                yield item
            yield from _open_targets(item)
    elif isinstance(value, list):
        for item in value:
            yield from _open_targets(item)


def _check_scenario(template, identifier):
    scenario = _retarget_benchmark_book(copy.deepcopy(template))
    scenario["id"] = identifier
    scenario["book"] = BOOK_KEY
    scenario["kind"] = "check"
    scenario["opt_in"] = True
    scenario["repeat"] = 1
    scenario.pop("sample", None)
    return scenario


def device_scenarios(catalog):
    """Reuse RC1's checked UI steps against the production FB2 book."""
    templates = {entry.get("id"): entry for entry in catalog.get("scenarios", [])}
    for source_id in ("check.page-turns", "check.chapters"):
        if source_id not in templates:
            raise ValueError("RC1 scenario template is missing: " + source_id)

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
             "check": "The FB2 book opened"},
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
    # The fixture has at least five navigation entries (introduction, four
    # titled chapters and one nested section), so chapter4 exists as in the
    # upstream template. _check_scenario retargets its inherited book opens.
    toc = _check_scenario(templates["check.chapters"], DEVICE_SCENARIOS[2])

    # The link panel is a real UI path: hold the numeric note reference on
    # the first page of chapter1 and open its preview. The production
    # converter emits the note body as a typed footnote aside, which is what
    # the engine collects for the in-page footnote preview.
    notes = {
        "id": DEVICE_SCENARIOS[3],
        "kind": "check",
        "opt_in": True,
        "repeat": 1,
        "book": BOOK_KEY,
        "setup": [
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
        ],
        "steps": [
            {"hold": {"link": NOTE_LINK_LABEL}},
            {"visible": "selectionLink"},
            {"press": "selectionLink"},
            {"widget": "linkPanel", "property": "visible", "is": True,
             "check": "The FB2 note preview opened"},
            {"settle": True},
        ],
        "teardown": [
            {"press": "linkClose", "if": "linkPanel"},
            {"press": "readingPage", "if": "readingMenuControlsTop"},
            {"settle": True},
        ],
    }
    return [opening, paging, toc, notes]


def prepare_device_inputs(source):
    """Write the scenario FB2 book and catalog into the candidate tree."""
    source = Path(source)
    fixture = build_fixture()
    book = source / BOOK
    book.parent.mkdir(parents=True, exist_ok=True)
    book.write_bytes(fixture)
    book_sha = digest(fixture)

    catalog_path = source / CATALOG
    original = json.loads(catalog_path.read_text())
    scenarios = device_scenarios(original)
    if any(target == "benchmark" for scenario in scenarios
           for target in _open_targets(scenario)):
        raise ValueError("An FB2 device scenario still tries to open the benchmark book")
    # Upstream check-evaluation requires the installed benchmark book file
    # (kobalt-benchmark.kepub.epub) in every evaluation package, regardless
    # of which book the scenarios open. Keep the pristine benchmark entry
    # packaged next to the FB2 fixture; our scenarios target BOOK_KEY.
    benchmark = original.get("books", {}).get("benchmark", {})
    benchmark_file = benchmark.get("file", "")
    benchmark_path = source / benchmark_file if benchmark_file else None
    if (benchmark.get("package") is not True or benchmark_path is None
            or not benchmark_path.is_file()
            or digest(benchmark_path.read_bytes()) != benchmark.get("sha256")):
        raise ValueError(
            "Upstream benchmark book is missing or differs from its pinned "
            "checksum; evaluation packaging requires it: " + str(benchmark_file))
    catalog = {
        "schema": 1,
        "kind": "kobalt-scenarios",
        "success_title": "FB2 device checks finished",
        "failure_title": "FB2 device checks failed",
        # A filter selects the opt-in check scenarios directly and turns
        # the default checks run (and its benchmark-book gate) off; the
        # FB2 entry is the "current" book the player may reopen. See the
        # module docstring for the launch model.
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
    catalog_path.write_text(
        json.dumps(catalog, ensure_ascii=False, indent=2) + "\n")
    return {
        "book": str(book),
        "sha256": book_sha,
        "scenarios": [entry["id"] for entry in scenarios],
    }


def inspect_device_archive(package, commit):
    """Check the evaluation archive contents and scenario catalog wiring."""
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
            raise ValueError(
                "FB2 device-checks package is incomplete: "
                + ", ".join(sorted(missing)))
        build = json.loads(archive.read(BUILD_INFO))
        if build.get("commit") != commit or build.get("modified") is not False:
            raise ValueError("FB2 device-checks source identity does not match the CI commit")
        catalog = json.loads(archive.read(SCENARIO_CATALOG))
        if "kobalt-eval/kobalt-benchmark.kepub.epub" not in names:
            raise ValueError(
                "FB2 device-checks package lacks the benchmark book required "
                "by upstream evaluation packaging")
        book = catalog.get("books", {}).get(BOOK_KEY, {})
        if book.get("file") != BOOK or book.get("package") is not True:
            raise ValueError("The device catalog does not package its FB2 book")
        # The Kobo host can only reopen the book opened first; the FB2 entry
        # must be that current book, selected through the catalog filter
        # (which replaces the default benchmark-gated checks run).
        if book.get("current") is not True or catalog.get("filter") != "check.fb2" \
                or catalog.get("checks") is not False:
            raise ValueError(
                "FB2 device-checks catalog does not use the current-book "
                "filter launch model")
        book_bytes = archive.read(PACKAGED_BOOK)
        if digest(book_bytes) != book.get("sha256"):
            raise ValueError("The packaged FB2 digest differs from the device catalog")
        if b'encoding="windows-1251"' not in book_bytes or b"long note" not in book_bytes:
            raise ValueError("The packaged FB2 is not the scenario fixture")
        actual = {entry.get("id") for entry in catalog.get("scenarios", [])}
        expected = set(DEVICE_SCENARIOS)
        if actual != expected:
            raise ValueError("Unexpected device scenario set: " + ", ".join(sorted(actual)))
        if any(entry.get("kind") != "check" or entry.get("book") != BOOK_KEY
               for entry in catalog.get("scenarios", [])):
            raise ValueError("FB2 device-checks scenarios must target the FB2 book as checks")
        if any(target == "benchmark" for entry in catalog.get("scenarios", [])
               for target in _open_targets(entry)):
            raise ValueError("The packaged FB2 scenarios still contain a benchmark open step")
        return {
            "book_sha256": digest(book_bytes),
            "scenarios": sorted(actual),
        }


def collect_device_package(source, destination):
    """Validate the ARM evaluation ZIP and write an explicit device handoff."""
    source = Path(source)
    destination = Path(destination)
    if destination.exists():
        raise ValueError("Refusing to overwrite FB2 device-checks destination: " + str(destination))
    provenance = json.loads((source / "series-provenance.json").read_text())
    commit = provenance.get("commit", "")
    layers = set(provenance.get("layers", []))
    planned = set(provenance.get("planned", []))
    if not FB2_LAYER_IDS <= layers or FB2_LAYER_IDS & planned:
        raise ValueError(
            "Production FB2 layers 050-110 must be in the prepared candidate, not planned")

    # Reuse the RC1 ZIP/bootstrap/manifest validation, then add the
    # eval-only checks above. This does not turn the build into acceptance.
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
        "scope": "production FB2 layers 050-110 on RC1; raw FB2 scenario book",
        "physical_device_validation": "unverified",
    }
    (destination / "fb2-device-checks.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n"
    )
    (destination / "INSTALL-RU.txt").write_text(
        """ПРОВЕРКА PRODUCTION FB2 (СЛОИ СЕРИИ 050–100) НА KOBO QT5.
Пакет собран из канонической RC1-серии (010+020+030+050–100+110): книга
fb2-device-check.fb2 открывается production FB2-провайдером, а не
диагностическим spike-конвертером. CI проверил ZIP, но физическое
устройство ещё не проверено — сценарии ниже и есть device-приёмка.

Сценарии (★ Kobalt Benchmark):
- check.fb2.open — открытие FB2 и возврат на сохранённую позицию;
- check.fb2.paging — перелистывание вперёд/назад;
- check.fb2.toc — оглавление, переход по главе, reopen на той же позиции;
- check.fb2.notes — удерживание числовой ссылки «1» и превью сноски.
Конвертер показывает числовой label ссылки, а исходный caption «long note»
в generated XHTML не сохраняется. Фикстура в windows-1251: кириллические
заголовки и текст проверяют декодирование на устройстве.

Установка: закройте Kobalt, сохраните резервную копию .adds/kobalt и .kobo.
Распакуйте полный ZIP в корень Kobo с объединением папок; не заменяйте целиком
.adds/kobalt или .kobo. Не распаковывайте KoboRoot.tgz вручную.
Извлеките устройство безопасно и дождитесь перезагрузки.

Запуск (важно): НЕ открывайте «★ Kobalt Benchmark» — он открывает
benchmark-epub, а сценарии FB2 ждут книгу fb2-device-check.fb2 как текущую.
Вместо этого откройте книгу «Проверочные сценарии FB2» из библиотеки
Kobalt: при необходимости добавьте папку kobalt-eval в сканируемые папки
библиотеки Kobalt, пересканируйте и откройте файл fb2-device-check.fb2.
Сценарии check.fb2.* стартуют сами после открытия книги; ключ каталога
fb2check помечен current, а фильтр check.fb2 выбирает эти сценарии и
отменяет benchmark-гейт обычной checks-проверки.
Отчёты: .adds/kobalt/diagnostics/validation-report.json и scenarios.jsonl.
После проверки верните обычный package и удалите evaluation-файлы по инструкции RC1.
""",
        encoding="utf-8",
    )
    print(str(artifact))
    print("sha256=" + artifact_sha)
    print("device=UNVERIFIED; production-fb2=layers-050-100")
    return artifact


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    prepare = commands.add_parser("prepare", help="write FB2 book and device scenarios")
    prepare.add_argument("--source", type=Path, required=True)
    collect = commands.add_parser("collect", help="validate and collect the Kobo evaluation ZIP")
    collect.add_argument("--source", type=Path, required=True)
    collect.add_argument("--destination", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "prepare":
        result = prepare_device_inputs(args.source)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        collect_device_package(args.source, args.destination)


if __name__ == "__main__":
    main()

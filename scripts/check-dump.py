#!/usr/bin/env python3
"""Сверка журнала Kobalt: historical beta12 по умолчанию и RC1-режим.

Читает `diagnostics/events.jsonl` из распакованного dump.zip (или одиночный
файл вида events-9.json — по одному JSON-объекту в строке) и печатает
в beta12-режиме короткий вердикт по пунктам historical checklist:

  B5б / S1  spare-skipped: сколько, с каким source и на какой размер;
            есть ли рядом full-document-ready и каким он пришёл;
  B9        поворот в режиме без фоновой сборки: срез или целая книга,
            и стали ли числа точными после кадра;
  B8        закрытие настроек без изменений: перерисовки дольше секунды и
            что к ним привело;
  S5        граница форматов: есть ли fb2-* события (EPUB их не даёт);
  S3        регресс: гейт трёх перелистываний, запас второй раскладки,
            полные раскладки и возвращённые кадры;
  раскладка на повороте: удержана ли раскладка прежнего размера
            (layout-retained), почему документ открылся целой книгой
            (chapter-mode), сколько шёл полный расчёт;
  числа из среза: где колонтитул остался без чисел (pages=0 при
            book_fraction) и что сказала плотность среза (slice-density,
            slice-density-skipped).

Запуск historical beta12 (по умолчанию):
    python3 scripts/check-dump.py <путь к events.jsonl или events-N.json>
    python3 scripts/check-dump.py <распакованная папка dump>

Запуск RC1:
    python3 scripts/check-dump.py --profile rc1 <путь к журналу или папке dump>

RC1-режим не использует beta12-specific вердикты. Он печатает только наблюдаемые
события и явно отмечает отсутствующие доказательства; отсутствующие события
не являются ни pass, ни доказательством работы контейнерной модели.

Код возврата 0 всегда: это отчёт для человека, а не гейт сборки.
"""

import argparse
import json
from pathlib import Path

SECONDS = 1000

# Fields promised by doc/reports/fb2-implementation-inventory.md §10.  A null
# value is allowed (for example error/reason); an absent key is reported.
RC1_EVENT_FIELDS = {
    "fb2-index": (
        "build_ms", "units", "synthetic_units", "cache_bytes", "cache_hit",
        "source_bytes", "ranges", "reason",
    ),
    "fb2-unit": (
        "index", "kind", "chars", "bytes", "parse_ms", "cache_hit", "large_unit",
    ),
    "fb2-binary": ("bytes", "verify_ms", "cache_hit", "error"),
    "fb2-cache": (
        "unit", "key_version", "hit", "reason", "bytes", "evicted",
    ),
    "open-window": (
        "first", "last", "units", "loaded_units", "bytes", "load_ms", "cache_hit",
    ),
    "fb2-position": ("from", "to", "unit", "migrated", "fallback"),
}
RC1_COMMON_EVENTS = (
    "open-end", "render-end", "frame-ready", "rotation-page-size",
    "header-state", "chapter-turn", "open-window", "crengine-render-split",
    "engine-cache-reuse", "whole-book-failed",
)


def find_events(path: Path) -> Path:
    if path.is_dir():
        candidate = path / "diagnostics" / "events.jsonl"
        if candidate.exists():
            return candidate
        for found in path.rglob("events*.json*"):
            return found
        raise SystemExit(f"в {path} нет events.jsonl")
    return path


def load(path: Path) -> list[dict]:
    events = []
    with path.open(encoding="utf-8", errors="replace") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            try:
                events.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    events.sort(key=lambda event: event.get("monotonic_ms", 0))
    return events


def at(events, second: float) -> str:
    return f"{second:8.1f} с"


def detect_mode(events, path: Path, profile: str = "beta12") -> str:
    """Режим рендеринга: применённая настройка, файл состояния, затем события.

    `spare-skipped` говорит, почему запасная раскладка не строилась, и выключенный
    датчик поворота (`rotation-not-automatic`) о режиме не говорит ничего: этот
    журнал не Hybrid по нему не определяется.
    """
    applied = [
        str(event.get("value"))
        for event in events
        if event.get("event") == "setting-changed"
        and event.get("setting") == "rendering_mode"
        and event.get("value")
    ]
    if applied:
        return f"{applied[-1]} (по setting-changed)"
    candidates = []
    if path.is_dir():
        candidates = [path / "userdata" / "settings.json"]
    else:
        candidates = sorted(path.parent.glob("state*.json"))
    for candidate in candidates:
        try:
            mode = json.loads(candidate.read_text(encoding="utf-8")).get("rendering_mode")
        except (OSError, json.JSONDecodeError):
            continue
        if mode:
            return str(mode)
    if profile == "beta12":
        skipped = [
            event
            for event in events
            if event.get("event") == "spare-skipped"
            and event.get("reason") != "rotation-not-automatic"
        ]
        if skipped:
            return "не hybrid (по spare-skipped)"
        if any(event.get("event") == "full-document-ready" and event.get("spare") for event in events):
            return "hybrid (по spare:true)"
    return "неизвестен"


def field(event: dict, *names, default=None):
    for name in names:
        if event.get(name) is not None:
            return event[name]
    return default


def print_spare(events) -> None:
    print("B5б / S1 — решение о запасе второй раскладки")
    spares = [event for event in events if event.get("event") == "spare-skipped"]
    ready = [event for event in events if event.get("event") == "full-document-ready"]
    pages = [event for event in events if event.get("event") == "rotation-page-size"]
    if not spares and not ready:
        print("  нет ни spare-skipped, ни full-document-ready")
        return
    for event in spares:
        print(
            "  spare-skipped {}: reason={} source={} {}x{} pages={}".format(
                at(events, (event["monotonic_ms"] - events[0]["monotonic_ms"]) / SECONDS),
                event.get("reason") or "-",
                event.get("source"),
                event.get("width"),
                event.get("height"),
                event.get("pages"),
            )
        )
    for event in ready:
        print(
            "  full-document-ready {}: pages={} size={} spare={}".format(
                at(events, (event["monotonic_ms"] - events[0]["monotonic_ms"]) / SECONDS),
                event.get("pages"),
                event.get("size"),
                event.get("spare"),
            )
        )
    for event in pages:
        print(
            "  rotation-page-size {}: {}".format(
                at(events, (event["monotonic_ms"] - events[0]["monotonic_ms"]) / SECONDS),
                event.get("size"),
            )
        )
    automatic = any(event.get("spare") for event in ready)
    if spares and automatic:
        print("  ВНИМАНИЕ: spare-skipped рядом с spare:true — проверьте, что режим не менялся")
    if spares and not ready:
        print("  вердикт: решение записано, второй раскладки нет — как и ожидается")
    if automatic and not spares:
        print("  вердикт: запас строится, событий о пропуске нет — как и ожидается")


def print_plans(events, mode: str) -> None:
    plans = [event for event in events if event.get("event") == "fb2-startup-plan"]
    if not plans:
        print("B9 — fb2-startup-plan нет вовсе (не FB2 или не тот режим)")
        return
    print("B9 — какая книга открывалась и по какому пути")
    for event in plans:
        print(
            "  {}: slice={} chapter_mode={} place_window={} saved_position={} cache_hit={}".format(
                at(events, (event["monotonic_ms"] - events[0]["monotonic_ms"]) / SECONDS),
                event.get("slice"),
                event.get("chapter_mode"),
                event.get("place_window"),
                event.get("saved_position"),
                event.get("cache_hit"),
            )
        )
    slices = [event for event in plans if event.get("slice")]
    if not slices:
        print("  вердикт: срез не открывался")
    elif "hybrid" in mode:
        print("  вердикт: срез открывался, режим hybrid — это норма")
    else:
        print("  вердикт: срез открывался в режиме {}, а заменять его некому — дефект B9".format(mode))


def print_rotations(events) -> None:
    origin = events[0]["monotonic_ms"]
    # reader-resize-reflow пишет режим с фоновой сборкой, reader-resize-text —
    # остальные; одного набора достаточно, иначе поворот считается дважды.
    starts = [event for event in events if event.get("event") == "reader-resize-reflow"]
    if not starts:
        starts = [event for event in events if event.get("event") == "reader-resize-text"]
    if not starts:
        print("Повороты — событий reader-resize-* нет")
        return
    print("Повороты — время до кадра и что было на экране")
    frames = [event for event in events if event.get("event") == "frame-ready"]
    transitions = [
        event for event in events if event.get("event") == "reader-viewport-transition"
    ]
    # Поворот даёт два-три resize-события подряд: отчёт считаем один раз.
    unique = []
    for event in starts:
        if not unique or event["monotonic_ms"] - unique[-1]["monotonic_ms"] > 1500:
            unique.append(event)
    starts = unique
    for start in starts:
        moment = start["monotonic_ms"]
        frame = next(
            (
                event
                for event in frames
                if moment < event["monotonic_ms"] <= moment + 25000
            ),
            None,
        )
        if frame is None:
            continue
        waiting = [
            event
            for event in transitions
            if moment < event["monotonic_ms"] <= frame["monotonic_ms"]
        ]
        reasons = ", ".join(
            "{} +{:.1f}".format(
                event.get("reason"), (event["monotonic_ms"] - moment) / SECONDS
            )
            for event in waiting
        )
        print(
            "  {}: кадр +{:.1f} с, страница {}; переходы: {}".format(
                at(events, (moment - origin) / SECONDS),
                (frame["monotonic_ms"] - moment) / SECONDS,
                frame.get("page"),
                reasons or "нет",
            )
        )


def print_header(events) -> None:
    states = [event for event in events if event.get("event") == "header-state"]
    if not states:
        print("B9 — header-state нет")
        return
    print("B9 — числа в колонтитуле")
    origin = events[0]["monotonic_ms"]
    for event in states:
        print(
            "  {}: pages={} estimated={} whole_book_ready={}".format(
                at(events, (event["monotonic_ms"] - origin) / SECONDS),
                event.get("pages"),
                event.get("estimated"),
                event.get("whole_book_ready"),
            )
        )


def print_estimates(events) -> None:
    """Две предварительные оценки страниц против настоящих (патч 070)."""
    origin = events[0]["monotonic_ms"]
    states = [event for event in events if event.get("event") == "header-state"]
    measured = [event for event in events if event.get("event") == "markup-estimate"]
    rows = [
        event
        for event in states
        if (event.get("slice_estimate_pages") or 0)
        or (event.get("model_estimate_pages") or 0)
    ]
    print("Оценки страниц — плотность среза и модель разметки")
    if not rows and not measured:
        print("  ни одной: у этих сборок обе оценки молчат")
        last = states[-1] if states else {}
        if last:
            print(
                "  модель: pages={} page={} reason={} parts={} bytes={} mapped={}".format(
                    last.get("model_estimate_pages"),
                    last.get("model_estimate_page"),
                    last.get("model_estimate_reason") or "нет поля",
                    last.get("model_estimate_parts"),
                    last.get("model_estimate_bytes"),
                    last.get("model_estimate_mapped"),
                )
            )
        return
    for event in rows:
        print(
            "  {}: плотность={} модель={} | страницы={} estimated={} viewport={}".format(
                at(events, (event["monotonic_ms"] - origin) / SECONDS),
                event.get("slice_estimate_pages"),
                event.get("model_estimate_pages"),
                event.get("pages"),
                event.get("estimated"),
                event.get("model_estimate_viewport") or "-",
            )
        )
    for event in measured:
        model = event.get("model") or {}
        print(
            "  {}: markup-estimate pages={} model={} parts={} bytes={} characters={} "
            "mapped={} layout_match={} reason={}".format(
                at(events, (event["monotonic_ms"] - origin) / SECONDS),
                event.get("pages"),
                model.get("pages"),
                model.get("parts"),
                model.get("bytes"),
                model.get("characters"),
                model.get("mapped"),
                model.get("layout_match"),
                model.get("reason") or "-",
            )
        )


def print_long_renders(events) -> None:
    origin = events[0]["monotonic_ms"]
    long_renders = [
        event
        for event in events
        if event.get("event") == "render-end" and (event.get("elapsed_ms") or 0) > 1000
    ]
    if not long_renders:
        print("B8 — перерисовок дольше секунды нет")
        return
    print("B8 — перерисовки дольше секунды (диалог показывается на них)")
    for event in long_renders:
        moment = event["monotonic_ms"]
        trigger = [
            other
            for other in events
            if moment - 6000 < other["monotonic_ms"] <= moment
            and other.get("event")
            in (
                "setting-changed",
                "reader-resize-text",
                "fb2-startup-plan",
                "opening-phases",
                "session",
            )
        ]
        names = ", ".join(
            "{} {}".format(
                other.get("event"),
                other.get("value") or other.get("status") or other.get("slice") or "",
            ).strip()
            for other in trigger[-3:]
        )
        print(
            "  {}: {:.0f} мс, страница {}; перед этим: {}".format(
                at(events, (moment - origin) / SECONDS),
                event.get("elapsed_ms"),
                event.get("page"),
                names or "—",
            )
        )


def print_layout_decisions(events) -> None:
    """Что решил движок на повороте: удержанная раскладка, окно или целая книга."""
    origin = events[0]["monotonic_ms"]
    sections = (
        ("rotation-page-size", "цель поворота"),
        ("layout-retained", "удержана ли раскладка прежнего размера"),
        ("chapter-mode", "открытие документа под новый размер"),
        ("spare-skipped", "запас второй раскладки отклонён"),
        ("full-document-ready", "целая книга готова"),
        ("full-document-returned", "целая книга возвращена"),
        ("crengine-render-split", "полный расчёт"),
        ("hybrid-adoption", "принятие целой книги"),
    )
    present = {
        name: [event for event in events if event.get("event") == name]
        for name, _ in sections
    }
    if not any(present.values()):
        print("Раскладка на повороте — событий нет")
        return
    print("Раскладка на повороте — решение и цена")
    for name, title in sections:
        for event in present[name]:
            fields = []
            for key in (
                "size",
                "live_size",
                "spare_size",
                "kept",
                "width",
                "height",
                "pages",
                "max_kib",
                "fast",
                "size_changed",
                "startup_slice",
                "kept_width",
                "kept_height",
                "spine_item",
                "slice_pages",
                "window_first",
                "total_ms",
                "page_before",
                "page_after",
                "place_kept",
                "reason",
                "source",
            ):
                if event.get(key) is not None:
                    fields.append("{}={}".format(key, event[key]))
            print(
                "  {}: {} — {}".format(
                    at(events, (event["monotonic_ms"] - origin) / SECONDS),
                    title,
                    " ".join(fields) or "-",
                )
            )
    slow = [event for event in present["crengine-render-split"] if (event.get("total_ms") or 0) > 5000]
    kept = [event for event in present["layout-retained"] if event.get("kept")]
    dropped = [event for event in present["layout-retained"] if event.get("kept") is False]
    if slow:
        print(
            "  вердикт: полных расчётов дольше 5 с — {}; удержанных раскладок {}, "
            "отклонённых {}".format(len(slow), len(kept), len(dropped))
        )
    elif present["crengine-render-split"]:
        print("  вердикт: полных расчётов дольше 5 с нет")


def print_missing_numbers(events) -> None:
    """Где читатель остался без чисел: проценты и часы вместо страниц."""
    origin = events[0]["monotonic_ms"]
    states = [event for event in events if event.get("event") == "header-state"]
    densities = [event for event in events if event.get("event") == "slice-density"]
    skips = [event for event in events if event.get("event") == "slice-density-skipped"]
    blank = [
        event
        for event in states
        if not (event.get("pages") or 0) and event.get("book_fraction") is not None
    ]
    print("Числа из среза — когда колонтитул остался без страниц")
    if not blank:
        print("  ни одного кадра без чисел: страницы были на экране всё время")
        return
    runs = []
    for event in blank:
        if not runs or event["monotonic_ms"] - runs[-1][-1]["monotonic_ms"] > 2000:
            runs.append([event])
        else:
            runs[-1].append(event)
    for run in runs:
        start = (run[0]["monotonic_ms"] - origin) / SECONDS
        length = (run[-1]["monotonic_ms"] - run[0]["monotonic_ms"]) / SECONDS
        nearest_density = next(
            (
                event
                for event in reversed(densities)
                if event["monotonic_ms"] <= run[0]["monotonic_ms"] + 1000
            ),
            None,
        )
        reason = "нет строки slice-density"
        if nearest_density is not None:
            reason = "плотность: {} из {} страниц, начало {} символов".format(
                nearest_density.get("pages"),
                nearest_density.get("total"),
                nearest_density.get("first"),
            )
        print(
            "  {}: {} строк header-state без чисел, {:.1f} с между первой и последней; {}".format(
                at(events, start), len(run), length, reason
            )
        )
    for event in skips:
        print(
            "  {}: плотность среза не посчитана — {}".format(
                at(events, (event["monotonic_ms"] - origin) / SECONDS),
                event.get("reason") or "-",
            )
        )
    if not skips and not densities:
        print("  вердикт: в сборке нет строк о плотности среза — что решил срез, журнал не говорит")
    elif densities and not skips:
        print("  вердикт: плотность среза считалась; её числа выше")


def print_gate(events) -> None:
    origin = events[0]["monotonic_ms"]
    entries = [event for event in events if event.get("event") == "pagination-entry"]
    armed = [event for event in entries if event.get("count")]
    if not entries:
        print("S3 — pagination-entry нет")
        return
    print(
        "S3 — входов в счёт {} , из них со счётом {}; первый со счётом {}".format(
            len(entries),
            len(armed),
            at(events, (armed[0]["monotonic_ms"] - origin) / SECONDS) if armed else "нет",
        )
    )


def print_formats(events) -> None:
    fb2 = [event for event in events if str(event.get("event", "")).startswith("fb2-")]
    print("S5 — событий fb2-* в журнале: {}".format(len(fb2)))
    if not fb2:
        print("  вердикт: журнал без FB2 — для EPUB это и нужно")


def print_rc1_common(events) -> None:
    """Count generic RC1 events without turning counts into a verdict."""
    print("RC1 — общие события (только количества)")
    for name in RC1_COMMON_EVENTS:
        count = sum(1 for event in events if event.get("event") == name)
        print("  {}: {}".format(name, count))
    failed = [
        event for event in events
        if event.get("event") == "open-end" and event.get("failed") is True
    ]
    print("  open-end failed=true: {}".format(len(failed)))
    print("  количества не доказывают spike §7, CI или device acceptance")


def rc1_container_rows(events):
    """Return (event name, events, absent required fields) for RC1 telemetry."""
    rows = []
    for name, fields in RC1_EVENT_FIELDS.items():
        selected = [event for event in events if event.get("event") == name]
        missing = sorted({
            field for event in selected for field in fields if field not in event
        })
        rows.append((name, selected, missing))
    return rows


def print_rc1_container(events) -> None:
    """Report RC1 container telemetry, never infer success from missing events."""
    print("RC1 — контейнерная модель (наблюдаемые события)")
    rows = rc1_container_rows(events)
    if not any(selected for _, selected, _ in rows):
        print(
            "  событий container telemetry нет; контейнерная модель и spike §7 "
            "не подтверждены журналом"
        )
        return
    for name, selected, missing in rows:
        if not selected:
            continue
        print("  {}: {}".format(name, len(selected)))
        if missing:
            print("    отсутствуют поля: {}".format(", ".join(missing)))
        else:
            print("    обязательные поля присутствуют")
    unit_indices = [
        event.get("index") for event in events
        if event.get("event") == "fb2-unit" and event.get("index") is not None
    ]
    if unit_indices:
        unique = sorted({str(value) for value in unit_indices})
        shown = ", ".join(unique[:8])
        suffix = " …" if len(unique) > 8 else ""
        print("  наблюдаемые идентификаторы units: {}{}".format(shown, suffix))
        print("  стабильность ID требует сравнения нескольких запусков")
    cache_events = [
        event for event in events
        if event.get("event") in ("fb2-unit", "fb2-cache", "open-window")
    ]
    if cache_events:
        hits = sum(
            1 for event in cache_events
            if event.get("hit") is True or event.get("cache_hit") is True
        )
        print("  наблюдения кеша: hit={}, total={}".format(hits, len(cache_events)))
    print(
        "  наблюдение не доказывает изоляцию кешей, spike §7, CI или "
        "device acceptance"
    )


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--profile", choices=("beta12", "rc1"), default="beta12",
        help="journal checklist profile (default: %(default)s)",
    )
    parser.add_argument("path", type=Path, help="events file or unpacked dump folder")
    args = parser.parse_args(argv)
    source_path = args.path
    path = find_events(source_path)
    events = load(path)
    if not events:
        raise SystemExit(f"{path}: пусто")
    origin = events[0]["monotonic_ms"]
    print(f"Профиль: {args.profile}")
    print(f"Журнал: {path} ({len(events)} строк)")
    print(
        "Длительность: {:.1f} с\n".format(
            (events[-1]["monotonic_ms"] - origin) / SECONDS
        )
    )
    mode = detect_mode(events, source_path, args.profile)
    print(f"Режим рендеринга: {mode}\n")
    if args.profile == "rc1":
        reports = (
            (print_rc1_common, (events,)),
            (print_rc1_container, (events,)),
        )
    else:
        reports = (
            (print_spare, (events,)),
            (print_plans, (events, mode)),
            (print_rotations, (events,)),
            (print_header, (events,)),
            (print_estimates, (events,)),
            (print_layout_decisions, (events,)),
            (print_missing_numbers, (events,)),
            (print_long_renders, (events,)),
            (print_gate, (events,)),
            (print_formats, (events,)),
        )
    for report, arguments in reports:
        report(*arguments)
        print()


if __name__ == "__main__":
    main()

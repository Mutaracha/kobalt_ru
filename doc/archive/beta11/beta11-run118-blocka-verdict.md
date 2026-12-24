# Вердикт run118 Block A (сборка 6c5f4af9): PASS-A подтверждён, поиск Hybrid работает

Дамп: коммит `5448778b` (`external/reports/6c5f4af/dump.zip` 1541931 Б).
Диагностика: `events.jsonl` 3047266 Б, 2026-12-08 20:16–20:24 UTC.
Сборка: `source_commit 6c5f4af9`, v1.0-beta.11, FW 4.38.23852, режим hybrid.
Книги: T = «Техногенные катастрофы I» (203 МБ, 55 глав), M = «Бойня номер пять» (малая, 11 глав).

## A1–A6: все шаги PASS

| # | UTC | Шаг | Книга | Всего | binidx | model_load | fp | Маркер |
|---|---|---|---|---|---|---|---|---|
| 1 | 20:16:49 | A1 | T | 69547 | build 31511 | 25577 | none→v3 | холод после clear |
| 2 | 20:18:11 | A2 | T | 390 | cache 104 | 249 | v3 exact | мгновенно |
| 3 | 20:19:04 | A3-pre | T | 1478 | cache 116 | 1277 | v3 | невидимый прелоад после ребута |
| 4 | 20:19:21 | A3-vis | T | 407 | cache 98 | 263 | v3 exact | видимо быстро |
| 5 | 20:23:03 | A4 | T | 3983 | cache 107 | 3804 | v3 | пост-USB: gate+index хит, холодная модель |
| 7 | 20:23:31 | A5-m | M | 3790 | — | 3550 | none | малая впервые: miss + пагинация 2162 |
| 8 | 20:23:46 | A5-T | T | 1372 | cache 101 | 1233 | v3 | кросс-книга T-после-M: gate-хит |
| 9 | 20:24:00 | A6 | M | 1355 | — | 1259 | v3 | малая повторно |

A3-ребут: startup 20:18:53 → interception-ready 20:18:57 (startup_ms 4322) →
drift -10800с (−3ч TZ) healed=True в opening-phases #3 → v3 gate пережил ребут.

## PASS-A по критериям (числа)

- **A1 пишет index_***: elapsed 31597 = cache 0 + build 31511 + save 85 (Δ1);
  build = scan 31472 + validate 38 (Δ1). metadata_reused=false, verification_skipped=false.
- **model_***: model_load 25577 = prepare 2576 + parse 195 + paginate 22140 = 24911
  (Δ666 = restart/locate + capture + coverImage).
- **engine-work-end несёт binary_***: binary_decode_ms=20255, decodes=190,
  bytes=159383685; loaded_pages=432.
- **A2 мгновенно** (390), **A3 видимо быстро** (407).
- **Тёплые**: 104/116/98/107/98/101 — все reused=true, skip=true, Δ≤1.
- **kobalt_peak_kib**: 95272.
- **Крашей: 0** (SIGABRT/SIGSEGV/bad_alloc — ни одного).
- **Drift/heal**: один heal −10800с (−3ч) после A3-ребута, gate v3 сработал.

## Состояние .cache в дампе

- `cr3cache.inx` 153 Б: **2 записи** (T + M), без clobber.
- `fb2-index-8eb4` 582747 Б (индекс T).
- 2 fingerprint v3 (KFB2FP03, 168 Б каждый).
- 2 cr3: T 308224 Б, M 871424 Б.
- Все тёплые открытия: fingerprint_reused=true, document_cache_hit=true.

## Поиск в гибридном режиме: подтверждён пользователем

Патчи 063 (маркер interception-ready) + 064 (блокировка pre-full поиска для FB2
startup-slice) + 065 («Идёт поиск, дождитесь результата»). Пользователь подтвердил
работу поиска. Маркер `interception-ready` присутствует в логе (20:18:57, 20:23:02).

## Нерешённые задачи LARGE-FB2 после этой приёмки

### Device-приёмка оригинала: ЗАКРЫТА

| Задача | Статус | Основание |
|---|---|---|
| A1–A6 телеметрия | ✅ done | Этот прогон: суммы точные, паритет с run117/118 |
| turns/TOC навигация | ✅ done | run118 Block B: прыжки p201/p12/p201, B4 Accurate |
| exact saved position | ✅ done | run118 Block B: close+reopen retained 0.18с |
| cancel/close | ✅ done | Множественные close/reopen циклы, 0 отказов |
| smoke малых книг | ✅ done | M cold 3790мс, M warm 1355мс |
| separated large-book preload | ✅ done | A3-pre 1478мс после ребута |

### Диагностированные дефекты: статус

| ID | Дефект | Статус после 5448778 | Основание |
|---|---|---|---|
| **B1** | CPU-bound hash ~11с | **ОТКРЫТ** | dir_hash=11247мс в A1; SHA-path vs latency hiding решение не принято |
| B2 | P1 retained-reopen теряет full_ | **не воспр.** | retained_book_hit=false везде; same-process retained reopen не случился |
| B3 | P2 intraprocess cache miss | **не воспр.** | inx 2 записи без clobber; все тёплые хиты |
| B4 | wasted restyle | латентный | не тестировался |
| B5 | dom_version split | латентный | не тестировался |
| B6 | 057 not a device fix | standing | не возвращать как активный слой |

### Архитектурные кандидаты: отложены (reassess after diagnosis)

Те же, что в `doc/reports/beta11-large-fb2-roadmap.md`: saved-middle, секционная
модель, prefix tuning, ленивый binary, bounded image decode, eliminate duplicate
copies, full document cache + stable reopen. Условие возврата — подтверждённый
ресурсный/DOM пик при импорте; не обещанная реализация.

> Пометка 24.12: ленивый binary и bounded image decode сняты с задач — не
> делаем. Архив оставлен как есть, см. `FB2_FORK_PLAN.md`, «Отложенные
> расширения».

## Bottom line

B11-LARGE-FB2 device-приёмка оригинала **закрыта**: A1–A6 PASS, turns/TOC/position/
cancel/close/smoke/preload — все подтверждены. Крашей нет, drift heal работает,
gate v3 пережил ребут. Единственный активный диагностированный дефект — **B1
CPU-bound hash ~11с** (dir_hash=11247мс); решение SHA-path vs latency hiding
остаётся открытым. B2/B3 не воспроизведены в чистой сессии. Поиск в Hybrid
подтверждён пользователем (патчи 063/064/065).

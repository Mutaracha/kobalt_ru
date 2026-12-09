# Тест B2+B3+B4: retained-reopen, idle cache miss, wasteful restyle

**Сборка:** будет CI run на коммите с патчем 067 (фикс B4)
**Патчи:** 010→067 (29 патчей), включая 066a (hash progress) + 067 (B4 fix)
**Предыдущая диагностика:** `external/reports/880c68b/dump.zip` (066a test)

> Скачайте артефакт `Kobalt-ru-beta11-candidate-qt5-UNVERIFIED-<sha>` из
> нового CI run после push.

## Контекст из логов 066a

| Параметр | Значение в 066a | Релевантность |
|---|---|---|
| `rendering_mode` | hybrid | ✓ Hybrid включён |
| `normalize_text_colors` | **True** | ✓ B4 активен |
| `slice` (все 6 fb2-startup-plan) | **False** | ✗ B2 не триггерится — все книги с saved_position |
| `retained_book_hit` (все 9) | **False** | ✗ B2/B4 не триггерятся — все через startup-opener |
| max idle gap | 41с | ✗ B3 не триггерится — нужно 49с |

**B2 не воспроизвёлся** потому что все FB2 имели сохранённую позицию → `slice=False`
→ нет фонового `full_` build → нет «Расчёт…» на reopen.

**B4 не воспроизвёлся** потому что все 9 открытий были `retained_book_hit=false`
(через startup-opener, не retained reopen).

## Подготовка

- Сохранить резервную копию `.adds/kobalt`.
- **P0.** В диагностике `startup`: `source_commit` начинается с нового SHA
  (после push 067). Если `880c68b0` — старая сборка без 067.
- `normalize_text_colors=true` уже включено (из settings) — не менять.
- `rendering_mode=hybrid` — не менять.
- Книги:
  - **Свежий Hybrid FB2 БЕЗ сохранённой позиции** — для B2 (нужен `slice=True`).
    Варианты: новый FB2 из комплекта `FB2-118-hybrid-books.zip`, ИЛИ очистить
    сохранённое состояние большого FB2 (удалить `.adds/kobalt/...state...`).
  - Большой FB2 (203МБ) — для B3.
  - Малый FB2 (`119-2-HYBRID-B`) — для B4 retained reopen.

## Блок E. B2 — retained-reopen теряет готовый full_

**Механизм:** close→reopen того же sliced FB2 (retained, тот же процесс, без
ребута) сбрасывает готовый фоновый `full_`, потому что `fullDocumentKey()` или
`size_` не совпадают с build-time. Каждый reopen показывает «Расчёт…».

### E1. Получить slice=True

Открыть **свежий Hybrid FB2 без сохранённой позиции** (или после очистки state).

ОЖИДАЕТСЯ в `fb2-startup-plan`:
- `slice=True` (а не False как в 066a)
- `saved_position=False`
- `chapter_mode=True`

✅ PASS: `slice=True` — фоновый full-document build запущен
❌ FAIL: `slice=False` — нужен другой FB2 или очистка state

### E2. Дождаться full-document-ready

После E1 — ждать в открытом ридере, не закрывать. Фон достраивает whole book.

ОЖИДАЕТСЯ:
- footer показывает реальные номера страниц (не «Расчёт…»)
- `engine-work-end` с `completed=True` и `loaded_pages` = полное число страниц

### E3. Close → retained reopen

После E2 (full ready):
1. **Закрыть книгу** (close, НЕ выход в библиотеку через Home — если возможно,
   использовать путь который сохраняет retained session)
2. **Переоткрыть ту же книгу** — через retained reopen (последняя книга при
   старте Kobalt в том же процессе, или закрыть→сразу открыть из recent)

ОЖИДАЕТСЯ:
- `retained_book_hit=true` в opening-phases (впервые!)
- footer показывает **реальные страницы** (если B2 не воспроизвёлся)
- ИЛИ footer показывает «Расчёт…» (если B2 воспроизвёлся)

✅ **B2 NOT reproduced:** retained reopen показывает готовые страницы, `retained_book_hit=true`
❌ **B2 reproduced:** retained reopen показывает «Расчёт…», full_ сброшен

### E4. Диагностика B2

Если B2 воспроизвёлся (E3 показывает «Расчёт…»):
- Проверить `fb2-startup-plan` на reopen: `slice=True` снова?
- Проверить `opening-phases`: `retained_book_hit=true`?
- Это подтверждает что full_ сбрасывается на retained reopen

Если B2 НЕ воспроизвёлся:
- Записать `retained_book_hit=true` — первый подтверждённый retained reopen
- B2 закрыт как не воспроизведённый (на текущей сборке)

## Блок F. B3 — idle cache miss

**Механизм:** parsed-cache miss без ребута после ~49с idle.

### F1. Open → close

Открыть большой FB2 (203МБ), дождаться открытия, **закрыть** (save=true).

ОЖИДАЕТСЯ:
- `document-cache-save` с `saved=true`
- `document_cache_hit=true` (если reopen сразу)

### F2. Wait 49+ seconds idle

После F1 — **не открывать ничего, не трогать устройство** 49+ секунд.

ОЖИДАЕТСЯ:
- Устройство может уйти в standby (это нормально)
- Таймер 49с — порог cache eviction

### F3. Reopen after idle

После F2 (49+с idle) — открыть ту же книгу.

ОЖИДАЕТСЯ в `opening-phases`:
- `fingerprint_reused=true` (gate hot)
- `document_cache_hit=?` — ключевой вопрос:
  - `true` → B3 не воспроизвёлся (cache выжил idle)
  - `false` → **B3 воспроизвёлся** (cache miss despite clean state)

✅ **B3 NOT reproduced:** `document_cache_hit=true` после 49с idle
❌ **B3 reproduced:** `document_cache_hit=false`, репарс несмотря на gate hot

### F4. Дополнительно: .cache listing

После F3 — сделать дамп `.cache` (если возможно через debug):
- Проверить `cr3cache.inx` — сколько записей? clobber?
- Проверить cr3 файлы — имена, размеры, mtimes

## Блок G. B4 — wasteful restyle (фикс 067)

**Механизм:** с патчем 067 `styled` больше не всегда true при
`normalize_text_colors=true`. Retained reopen без изменения настроек не
должен давать лишний restyle.

### G1. Cold open → retained reopen (та же книга)

1. Clear caches → открыть большой FB2 (cold)
2. Дождаться открытия
3. **Закрыть** → **переоткрыть** через retained reopen (та же книга, тот же процесс)

ОЖИДАЕТСЯ в `opening-phases` на reopen:
- `retained_book_hit=true`
- `directory_ms` ~0 (warm, gate HIT)
- `model_prepare_ms` ~0 (retained layout, no restyle)

✅ PASS: retained reopen без restyle (`model_prepare_ms` ~0, fast)
❌ FAIL: retained reopen делает полный restyle (`model_prepare_ms` ~2500+)

### G2. Сравнение до/после 067

Если есть логи 066a с retained reopen (когда `retained_book_hit=true`):
- До 067: `styled=true` всегда → `model_prepare_ms` ~2500 на retained reopen
- После 067: `styled=false` при unchanged settings → `model_prepare_ms` ~0

> Примечание: в 066a все 9 открытий были `retained_book_hit=false`, так что
> прямого сравнения нет. G1 на новой сборке даст первое измерение.

## Итог

| Блок | Дефект | Критерий PASS |
|---|---|---|
| E | B2 | retained reopen показывает готовые страницы (не «Расчёт…») |
| F | B3 | `document_cache_hit=true` после 49с idle |
| G | B4 | retained reopen без restyle (`model_prepare_ms` ~0) |

- **B2 NOT reproduced** → закрыт (на текущей сборке)
- **B2 reproduced** → нужен diagnostics-патч (лог fullKey_ vs fullDocumentKey)
- **B3 NOT reproduced** → закрыт
- **B3 reproduced** → нужен mid-check .cache дамп
- **B4 PASS** → фикс 067 работает (perf only)
- **B5** — latent, не тестируется сегодня (DOM_VERSION=current)

## Что НЕ тестируется

- B5 (dom_version split) — latent, `DOM_VERSION_CURRENT=20260812=current`, не
  воспроизводится до будущего bump
- 066b (SHA-path) — отложен, design-документ готов

## Связанные

- Scope: `doc/reports/beta11-b1-b2-b5-scope.md`
- 066a verdict: `doc/reports/beta11-066a-verdict.md`
- 066b design: `doc/reports/beta11-066b-design.md`
- B2/B3 root cause: `doc/reports/beta11-fb2-recount-rootcause.md`

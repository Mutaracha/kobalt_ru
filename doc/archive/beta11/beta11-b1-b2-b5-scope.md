# B2–B5: условия воспроизведения и B1: скоуп (SHA-путь + latency hiding)

## B2–B5: условия воспроизведения

### B2 (P1): retained-reopen теряет готовый full_

**Механизм:** close→reopen одного и того же sliced FB2 (retained, тот же процесс,
без ребута) сбрасывает готовый фоновый `full_`, потому что `fullDocumentKey()` или
`size_` не совпадают с build-time. Каждый reopen показывает «Расчёт…».

**Условия воспроизведения:**

1. Открыть FB2 в Hybrid (slice, `fb2StartupSlice_=true`)
2. Дождаться `full-document-ready` (фон достроил whole book)
3. **Закрыть книгу** (close, не выход в библиотеку)
4. **Переоткрыть ту же книгу через retained-путь** — НЕ через startup-opener
   (library tap), а через retained reopen (последняя книга при старте Kobalt
   в том же процессе, или закрыть→сразу открыть из recent)
5. Наблюдать: footer показывает «Расчёт…» вместо готовых страниц

**ВОСПРОИЗВЁЛСЯ** (device test 5131f8b3, OPEN #9): retained reopen после
slice=True cold open. full_ сброшен, «Расчёт…» на reopen, background Full
document work runs again. Timeline и root cause в вердикте
`doc/reports/beta11-b2-b3-b4-verdict.md`.

**Почему не воспроизвёлся в 5448778b:** все 9 открытий шли через
`startup-opener` (`retained_book_hit=false` везде). Retained-переоткрытие
в том же процессе не случилось — каждый open был новым library tap после
startup-opener. Для воспроизведения нужен retained reopen без выхода в
библиотеку.

**Решающий шаг:** diagnostics-only патч **068 реализован** — лог
`full-document-reset` (key_match, size_match, full_key, live_key, full_size,
live_size, fb2_startup_slice) при каждом сбросе full_ в `prepareFullDocument`,
plus `key` + `size` в `full-document-ready` для сравнения build-time vs
reset-time. Один device run найдёт flipper. Серия 010→068 (30 патчей) чистая.

**ROOT CAUSE НАЙДЕН** (device test 958f3540): `dropSideDocuments()` в
`rebindResources()` безусловно сбрасывает `full_`. На retained reopen
(`opening_job.cpp:155` → `rebindResources` → `dropSideDocuments` →
`full_.reset()`), full_ теряется. 0 `full-document-reset` событий + идентичный
key/size (`fa0bac40686d3f3b`, 1264x1632) на всех 3 билдах → full_ теряется НЕ
через key/size mismatch, а через `dropSideDocuments`. Разница Test 1 (page
turn, B2 не воспроизвёлся) vs Test 2 (no page turn, B2 воспроизвёлся): page
turn → `go()` adopt'ит full_ в main document → на reopen dropSideDocuments
сбрасывает уже-null full_ → main document = full book → нет rebuild. Без page
turn → full_ separate → dropSideDocuments сбрасывает → rebuild → «Расчёт…».

**Фикс применён и ПРИНЯТ — патч 069**: preserve `full_`, `fullKey_`, `fullSize_`
через `dropSideDocuments()` в `rebindResources()` (move aside → drop → restore).
Device test (b872f7a5): retained reopen без page turn → full_ preserved →
страницы сразу, 0 `full-document-reset`, 0 crash. Вердикт:
`doc/reports/beta11-069-verdict.md`.

### B3 (P2): intraprocess parsed-cache miss

**Механизм:** parsed-cache miss без ребута — clobber общего `.inx` + purge
неиндексированных, либо flip имени save/lookup по `dom_version`.

**Условия воспроизведения (два варианта):**

**Вариант A (без ребута, внутрипроцессный):**
1. Открыть книгу, закрыть (save=true)
2. Подождать ~49 секунд (не открывать ничего)
3. Открыть ту же книгу → `document_cache_hit=false`, репарс 7200мс
4. При этом gate hot (`fingerprint_reused=true`)

**Вариант B (после ребута):**
1. Открыть книгу, закрыть (save=true)
2. Ребут
3. Открыть → `document_cache_hit=false`, репарс, несмотря на стабильное
   имя файла (все CRC входы проверены)

**ВОСПРОИЗВЁЛСЯ** (device test 5131f8b3, OPEN #12): 130с idle с множественными
suspend/resume (БЕЗ ребута) → `document_cache_hit=False`, `fp_reused=False`,
`fp_record=none`, full cold open (dir_hash=10931). F4 cache dump чистый (1 inx
entry, 2 FP v3, 1 binidx). Подозрение: suspend меняет file timestamps →
stableIdentity drift → gate miss (drift healing 059i лечит только whole-hour
quantum). Вердикт: `doc/reports/beta11-b2-b3-b4-verdict.md`.

Variant A (49с idle без suspend): NOT reproduced (106.7с gap с 1 suspend →
cache_hit=True).

**Почему не воспроизвёлся в 5448778b:** `.cache` чистый — `cr3cache.inx` 153 Б,
2 записи без clobber, все тёплые открытия `document_cache_hit=true`. Нет
49-секундного окна без открытий; нет ребута между открытиями одной книги.

**Решающий шаг:** diagnostics патч **071 реализован** — лог
`fingerprint-gate-detail` при gate miss: `file_exists` (существует ли файл
физически), live stable identity (size/mtime/ctime), record kind, drift. Один
device run после suspend покажет: файл исчез (filesystem) или identity
дрейфнул (suspend поменял timestamps). Серия 010→071 (33 патча) чистая.

Mid-check дамп `.cache` без очистки: дамп до open 3, после open 3, вокруг
large→small→large. Проверить: имена файлов (точный `crc.flags`), размеры,
mtimes, `REND_PARAMS` header каждого файла.

### B4: wasted restyle в updateAppearance

**Механизм:** `styled` всегда true при `normalize_text_colors=true` —
бесконтрольный член вместо сравнения.

```cpp
// engine_document.cpp, updateAppearance:
const bool styled = comicsChanged || normalizeTextColors != comicsChanged
        || normalizeTextColors_ || ...;
//                                       ^^^ bare live member, not a comparison
```

**Условия воспроизведения:**
- `normalize_text_colors=true` (настройка пользователя)
- Любой retained open → `styled=true` → лишний restyle каждый раз
- Члены сохраняют значения → ключ не меняется → только perf, не корректность

**Воспроизводится всегда** при `normalize_text_colors=true`. Не зависит от
сценария. **Фикс применён и ПРИНЯТ — патч 067** (`normalizeTextColors != normalizeTextColors_`
вместо bare члена + nonsensical `!= comicsChanged`). Device-тест (5131f8b3):
warm reopens показывают `model_prepare_ms=6-34` (no restyle). Perf only.

### B5: dom_version main/build split

**Механизм:** `domVersion_ = position.isEmpty() ? gDOMVersionCurrent
: saved.dom_version`. Main с сохранённой позицией использует старую версию;
position-stripped background build использует новую.

**Условия воспроизведения:**
- **Сегодня НЕ воспроизводится** — `domVersion_=20260812 == gDOMVersionCurrent`
- **Срабатывает после будущего bump `DOM_VERSION_CURRENT`**: mains с старыми
  saved positions используют старую версию, builds используют новую →
  постоянный main/build cache split-brain для каждой sliced книги

**Root cause:** `configure()` проверял `position.isEmpty()` для выбора domVersion_.
Background build (`prepareFullDocument`) убирает position из saved, но оставляет
`dom_version` из `state()`. configure() видел пустой position → брал `gDOMVersionCurrent`,
игнорируя `dom_version`. После bump: main = old, build = new → split.

**Фикс применён — патч 070**: `configure()` проверяет `dom_version` field presence
первым. Если есть (main reopen или build carrying из state()) → использует его.
Fallback на position-heuristic только для старых states без field. Превентивный.

---

## B1: CPU-bound hash ~11с — SHA-путь + latency hiding

### Что измерено (лог 5448778b, A1 холодный)

| Фаза | Время | Что происходит |
|---|---|---|
| `directory_hash_ms` | 11247мс | inspection: полный SHA256 203МБ (publication_fb2.cpp) |
| `index_build_scan_ms` | 31472мс | binary index: read+parse+base64+hash (fb2_binary_index.cpp) |
| `model_paginate_ms` | 22140мс | layout pagination (вкл. ~20с binary_decode 152МБ) |

### Избыточность: двойной read+hash

На холодном открытии файл читается и хешируется **дважды**:

1. **Inspection** (`inspectFb2`, publication_fb2.cpp:117-130): читает 64KB-чанками,
   SHA256 → `fingerprint_`. ~11с. **Без progress reporting** — UI frozen.
2. **Binary index build** (`BinaryIndex::build`, fb2_binary_index.cpp:150): читает
   весь файл в single-pass (`Input`), SHA256 как side effect → верифицирует
   `input.hash.result().toHex() != expected`. ~31с (scan = read+parse+base64+hash,
   неразделимы в коде).

На тёплом открытии identity gate (059f/059i) skip'ает inspection hash
(`fingerprint_reused=true`), и `skippedReverification_` skip'ает binary index
verify. Избыточность — только на холодном.

### Подход 1: SHA-путь — eliminate redundant inspection hash

**Идея:** на холодном открытии binary index build всё равно читает+хеширует файл.
Inspection hash (~11с) избыточен — пусть binary index **производит** fingerprint
вместо верификации.

**Что нужно изменить:**

1. **`BinaryIndex::build()`** — принимать пустой `expected`:
   - `expected` непустой → верифицировать (теплый cache hit без identity match)
   - `expected` пустой → **произвести** fingerprint из `input.hash.result().toHex()`,
     сохранить в `fingerprint_`
   - Строка 248: `if (expected.size() == 64 && input.hash.result().toHex() != expected) return fail(Error::Changed);`
     иначе `fingerprint_ = input.hash.result().toHex();`

2. **`BinaryDocument::open()`** — на холодном (нет fingerprint record):
   - передать пустой `expected` в `build()`
   - получить произведённый fingerprint обратно
   - сохранить cache под правильным fingerprint-derived именем

3. **`inspectFb2()`** — на холодном (нет fingerprint record, нет binary index cache):
   - skip полный SHA256 hash
   - produce provisional fingerprint (empty или identity-based) для cache lookup
   - `loadCache` fail'ит (нет cache) → `build` с пустым expected → производит
   - feed-back произведённого fingerprint в inspection для fingerprint record

4. **`opening_job.cpp`** — handle deferred fingerprint:
   - `state.digest` устанавливается после binary index build, не до
   - cache saving использует произведённый fingerprint

**Сложность:** средняя. Требует изменений в 4 файлах, но логика изолирована.
Не ломает теплый путь (identity gate + cache hit остаются).

**Эффект:** −11с на холодном открытии (один read+hash вместо двух).

### Подход 2: Latency hiding — progress reporting во время hash

**Идея:** inspection hash (~11с) и binary index scan (~31с) не сообщают прогресс
→ UI frozen. Добавить chunk-level progress reporting.

**Что нужно изменить:**

1. **`Publication::inspect()`** — добавить `std::function<void(int)> progress`:
   - В hash loop (publication_fb2.cpp:122-130): `progress(int(source.pos() * 100 / length))`
   - `inspectSource()` передаёт `job.report(OpeningStage::Content, percent)`

2. **`BinaryIndex::build()`** — добавить progress callback:
   - В scan loop (fb2_binary_index.cpp:189): `progress(int(input.position * 100 / size))`
   - `BinaryDocument::open()` передаёт callback из opening_job

3. **`BinaryDocument::open()`** — принимать и передавать progress callback

**Сложность:** низкая. Добавка callback-параметра в 3 функции, вызов в 2 loops.

**Эффект:** progress bar движется 0→100% во время hash+scan вместо frozen 0-3%.
Не экономит время, но убирает «выглядит зависшим».

### План реализации

Оба подхода независимы и комплементарны:

| # | Подход | Эффект | Сложность | Статус |
|---|---|---|---|---|
| 066a | Latency hiding: progress reporting | UX: bar движется | низкая | **ПРИНЯТ (PASS-066a)** |
| 066b | SHA-path: binary index produces fingerprint | −11с холодный open | средняя | **РЕАЛИЗОВАН (патч 072)** |

Рекомендация: **сначала 066a** (быстро, сразу улучшает UX), **затем 066b**
(архитектурная экономия). Лог диагностики 062 уже показывает где что — после
066a можно измерить, не перекрылся ли hash с model work, и решить нужен ли 066b.

### 066b — design-документ

Подробная архитектура 066b написана в `doc/reports/beta11-066b-design.md`.
Ключевые находки анализа кода:

1. **Chicken-and-egg:** binary index cache именуется по fingerprint
   (`fb2-index-<fpHash>`), но fingerprint производится самой `BinaryIndex::build`.
   Без fingerprint нельзя найти существующий кеш → нельзя skip inspect hash
   безопасно. Regression-риск: fp cache evicted + binidx cache alive →
   11с→31с (rebuild вместо cache load). Реалистичный сценарий (17+ малых FB2
   заполняют 16 fp слотов, evicting большой FB2's fp slot, но 4 binidx slots
   для больших FB2 выживают).

2. **Ordering dependency:** `state.digest` потребляется в 5 местах ДО
   binary build (`savedMatches`, `bindInspectedFingerprint`, `binaryIndexSlot`,
   `retainedHit`, `setDocumentCache`). `mergeSavedState` требует `savedMatches`
   до `bindResources`, но binary document открывается ВНУТРИ `bindResources`.
   Жёсткая циклическая зависимость.

3. **Решение (подход A):** KFB2IDX2 format — cache именуется по `stableIdentity`
   (size/mtime/ctime), хранит identity + content samples для валидации без
   re-hash. 8 файлов, формат кеша, reorder opening sequence. Единственный
   подход без regression.

4. **Альтернатива:** отложить 066b если 066a + model pipelining достаточно
   (hash перекрывается model work). Решение после device-теста 066a.

### 066a — ПРИНЯТ (PASS-066a)

Патч `platforms/beta11/patches/066a-fb2-hash-progress.patch` (28-й в серии).
Device-тест пройден (CI run `48159566538`, commit `880c68b0`, диагностика
`external/reports/880c68b/dump.zip` commit `7b7a8ce`). Вердикт:
`doc/reports/beta11-066a-verdict.md`.

Пользователь: «бар движется, хоть и не равномерно. но это не проблема, меня
устраивает. замираний или багов не заметил.»

Все 6 блоков C1–C6 + телеметрия D подтверждены. 9 открытий: cold hash ~11с
(bar двигался), warm мгновенно (gate HIT), post-reboot gate healed (drift
−10800с), cancel во время hash работает, малый FB2 и EPUB без изменений.
Кеш чистый (2 FP v3, inx 2 записи no clobber, 1 binidx). 0 crash.

Измерение перекрытия: hash (11с) НЕ перекрывается с binidx build (31с) и
model (25с) — строго последовательно. 066b сэкономил бы полные 11с, но
066a достаточен для UX. **066b реализован — патч 072**: BinaryIndex::build
производит fingerprint как side effect single-pass scan. inspectFb2 skip hash
на cold fp-miss → build produces → feed-back в bindResources. −11с cold open.
Серия 010→072 (34 патча), CI pending.

### Применимость

- Только raw FB2 >32МБ (binidx gate 055). Малые FB2 без binary index —
  inspection hash остаётся (нет redundancy).
- EPUB не затронут (другой pipeline, нет binary index).
- Тёплый путь не меняется (identity gate + cache hit уже skip'ают hash).

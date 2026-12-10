# 066b Design: SHA-path — BinaryIndex produces fingerprint

**Status:** design document (реализация отложена до компиляции)
**Связанные:** `doc/archive/beta11/beta11-b1-b2-b5-scope.md` (B1 scope), патч 066a (`880c68b0`)

## Суть

На холодном открытии большого raw FB2 (~203 МБ) файл читается+хешируется
**дважды**:

| Проход | Где | Что делает | Время (run118 A1) |
|---|---|---|---|
| 1 | `inspectFb2` (publication_fb2.cpp:117-140) | SHA256(len-prefix + content), 64KB chunks | ~11с |
| 2 | `BinaryIndex::build` (fb2_binary_index.cpp:150-285) | single-pass: read + tokenize XML + base64-decode binaries + SHA256 (side effect) | ~31с (scan) |

Оба прохода читают весь файл целиком и оба накапливают SHA256 через
`hash.addData(block)`. Префикс длины **идентичен**: `inspectFb2` использует
`append32` дважды (4+4 байта LE), `Input::prefix` использует
`qToLittleEndian(quint64)` (8 байт LE) — те же 8 байт little-endian 64-битной
длины. Fingerprint, произведённый build, **гарантированно совпадает** с тем,
что произвёл бы inspectFb2.

066b: пусть `BinaryIndex::build` **производит** fingerprint вместо
верификации, а `inspectFb2` пропускает свой отдельный hash. Экономия: ~11с
на холодном открытии (один read+hash вместо двух).

## Текущий поток (cold open, оба кеша miss)

```
runOpening
  inspectSource                                    ← SHA256 hash #1 (~11с)
    publication.inspect(file, fpCacheSlot, progress)
      inspectFb2: fp cache MISS → hash loop → fingerprint_  ← ~11с
    state.digest = publication.fingerprint()       ← fingerprint известен ЗДЕСЬ
    state.savedMatches = saved["fingerprint"] == state.digest
    state.syncDigest = kosync::documentDigest(file)  ← sampled MD5, дёшево
    [legacy sha256 path if no saved fingerprint]
  mergeSavedState                                  ← зависит от savedMatches
    if (!savedMatches) saved = {}  ←discard position/bookmarks
  bindResources
    state.resources = job.factory(sizes, ...)      ← LocalResources с fingerprint
    bindInspectedFingerprint(state.digest)         ← валидирует fingerprint
    bindInspectedSourceIdentity(...)               ← валидирует identity
    binaryDocument(cancelled, binaryIndexSlot(docCache, state.digest))
      → prepare() → BinaryDocument::open(path, size, fingerprint, ...)
        loadCache(cacheFile, fingerprint, size)    ← MISS
        skippedReverification = false
        build(file, fingerprint, stopped)          ← SHA256 hash #2 (~31с scan)
        saveCache(cacheFile)                       ← пишет fb2-index-<fp>
  openCold
    setDocumentCache(docCache, state.digest, ...)  ← cacheFingerprint_
    openResources(...)
      → reader_source.cpp:609 binaryDocument(cancelled, binaryIndexSlot(...))
        → prepare() → уже закеширован, мгновенно
```

**Тёплый путь (fp cache HIT):** inspectFb2 не хеширует (identity gate),
BinaryDocument::open: loadCache HIT + skippedReverification (inspection
hashed this generation). ~0с. 066b не затрагивает.

## Проблема 1: Chicken-and-egg — кеш именуется по fingerprint

`binaryIndexSlot(documentCachePath, fingerprint)` (fb2_binary_document.cpp:107)
строит путь кеша из первых 64 бит hex-fingerprint:
`<dir>/fb2-index-<fp[0:16]>`.

`loadCache(path, fingerprint, size)` (fb2_binary_index.cpp:333) требует
64-hex fingerprint для валидации (строка 347: `candidate.fingerprint_ != fingerprint`).

Если inspectFb2 пропускает hash → fingerprint пуст → нельзя вывести путь
кеша → нельзя найти существующий binary index cache.

### Сценарий regression

Fingerprint cache (16 слотов) evicted, binary index cache (4 слота) alive:

- **Сейчас:** inspectFb2 hash (~11с) → fingerprint → loadCache HIT →
  skippedReverification (identity match) → ~11с
- **066b наивный:** inspectFb2 skip → нет fingerprint → binaryIndexSlot
  возвращает пусто → loadCache не вызывается → build с пустым expected →
  ~31с. **Regression: 11с → 31с.**

### Когда это реально

binaryIndexSlots=4, fingerprintCacheSlots=16. Regression требует: fingerprint
слот книги evicted (не в top-16 recent), но binary index слот alive (в top-4
recent). Для одного линейного pattern opening это противоречиво (top-4 ⊂
top-16). НО: малые FB2 (<32МБ, без binidx gate) создают fingerprint слоты,
но не binary index слоты. Пользователь с 17+ малыми FB2 + одним большим FB2:
fingerprint слот большого evicted, binary index слот (если в top-4 больших)
alive. **Реалистичный сценарий.**

## Проблема 2: Ordering dependency — fingerprint потребляется до производства

`state.digest` (fingerprint) используется в **пяти** местах ДО того, как
`BinaryIndex::build` мог бы его произвести:

| # | Где | Что | Когда |
|---|---|---|---|
| 1 | inspectSource:193 | `savedMatches = saved["fingerprint"] == state.digest` | до mergeSavedState |
| 2 | bindResources:108 | `bindInspectedFingerprint(state.digest)` | в bindResources |
| 3 | bindResources:129 | `binaryIndexSlot(docCache, state.digest)` | в bindResources |
| 4 | bindResources:134 | `retainedHit = ... && job.retainedHash == state.digest` | в bindResources |
| 5 | openCold:319 | `setDocumentCache(docCache, state.digest, ...)` | в openCold |

Текущий порядок: `inspectSource → mergeSavedState → bindResources → openCold`.

`mergeSavedState` (строка 247: `if (!state.savedMatches) saved = {}`) **должен**
знать savedMatches ДО bindResources. savedMatches требует state.digest.
BinaryDocument открывается ВНУТРИ bindResources (строка 128). Значит
fingerprint производится внутри bindResources, но нужен до и в начале
bindResources.

**Это жёсткая циклическая зависимость.** Нельзя просто отложить state.digest
до binary build — mergeSavedState и bindInspectedFingerprint уже отработали.

## Подходы

### Подход A: Directory scan + identity-keyed cache (KFB2IDX2)

**Идея:** binary index cache именуется по stableIdentity (size/mtime/ctime),
не по fingerprint. Формат KFB2IDX2 хранит identity + content samples для
валидации без re-hash.

**Поток:**
1. inspectFb2: fp cache MISS → probe binary index cache по stableIdentity
   (directory scan `fb2-index-*` или новый naming `fb2-index-<stableId>`)
   - HIT: loadCache по identity + samples → adopt fingerprint из кеша → skip hash
   - MISS: skip hash → пустой fingerprint (provisional)
2. BinaryDocument::open с пустым fingerprint:
   - loadCache по stableIdentity → MISS (уже пробовали в inspectFb2)
   - build с пустым expected → **производит** fingerprint из input.hash.result()
   - saveCache под stableIdentity-derived путём
3. Feed-back: BinaryDocument.producedFingerprint() → state.digest →
   re-validate savedMatches

**Изменения файлов (8+):**
- `fb2_binary_index.h`: `build()` принимает пустой `expected`; новый accessor
  `producedFingerprint()`; `loadCache` variant по identity
- `fb2_binary_index.cpp`: build строка 162 `if (expected.size() != 64) return fail`
  → `if (!expected.isEmpty() && expected.size() != 64) return fail`; строка 248
  verification → conditional; `fingerprint_ = expected.isEmpty() ?
  input.hash.result().toHex() : expected`; saveCache/loadCache KFB2IDX2 format
- `fb2_binary_document.h`: `open()` принимает пустой fingerprint; новый
  `producedFingerprint()` accessor
- `fb2_binary_document.cpp`: open — loadCache по identity; build с пустым;
  feed-back produced fingerprint; cache slot naming по stableIdentity
- `publication.h` / `publication_fb2.cpp`: inspectFb2 — на fp cache miss,
  probe binary index cache; skip hash; provisional fingerprint
- `local_resources.cpp`: prepare() — передаёт пустой fingerprint в
  BinaryDocument::open; reads back produced fingerprint
- `resource_cache.h` / `resource_cache.cpp`: BinaryAccess возвращает produced
  fingerprint; bindInspectedFingerprint handles empty → re-bind after production
- `opening_job.cpp`: split mergeSavedState (appearance-only first, position after
  fingerprint); defer savedMatches; re-bind fingerprint after binaryDocument

**Плюсы:** полное решение, no regression, −11с на cold open.
**Минусы:** формат кеша KFB2IDX1→KFB2IDX2 (миграция/invalidation), identity
validation с samples (дублирует fingerprint gate логику), reorder opening
sequence, ~8 файлов, высокий regression-риск. Нет компиляции в sandbox — CI
поймает ошибки, но iterate медленный.

### Подход B: True-cold-only optimization

**Идея:** skip inspect hash ТОЛЬКО когда оба кеша гарантированно miss.
Если fp cache miss, probe binary index cache по directory scan — если найден,
adopt его fingerprint (но валидация требует re-hash... см. ниже).

Проблема: даже если binary index cache найден по directory scan, его
валидация требует либо fingerprint (неизвестен), либо re-hash (matchesSource
~31с — regression), либо identity (format change = подход A).

Без identity validation (формат KFB2IDX1), directory scan бесполезен: найдя
кеш, нельзя его принять без re-hash. Значит подход B без формата KFB2IDX2
работает **только для true-cold** (оба miss): skip inspect hash, build
produces fingerprint. Для fp-miss+binidx-hit: inspect hash остаётся (как
сейчас). Для fp-hit: identity gate (как сейчас).

**Изменения файлов (5):**
- `fb2_binary_index.h/cpp`: build принимает пустой expected, производит fingerprint
- `fb2_binary_document.h/cpp`: open с пустым fingerprint когда fp cache miss
  AND binary index cache miss (как узнать? → inspectFb2 probe)
- `publication_fb2.cpp`: inspectFb2 — на fp cache miss, probe binary index
  cache (loadCache с known fingerprint? нет... см. проблему)

**Проблема:** inspectFb2 не знает, есть ли binary index cache (не знает
путь — он fingerprint-derived). Чтобы узнать, нужно fingerprint. Chicken-and-egg
снова. Единственный способ probe без fingerprint — directory scan, но валидация
найденного кеша без fingerprint требует re-hash или identity format.

**Вывод:** подход B без KFB2IDX2 — не реализуем корректно. Сводится к подходу A
или к «skip hash unconditionally on fp miss» (подход D ниже).

### Подход C: Full reorder of opening sequence

**Идея:** переставить mergeSavedState и bindInspectedFingerprint ПОСЛЕ
binary document open. inspectFb2 skip hash → binaryDocument open → build
produces fingerprint → state.digest → savedMatches → mergeSavedState →
bindInspectedFingerprint → retainedHit → openCold.

**Изменения:** те же 8 файлов, плюс глубокий reorder runOpening.
mergeSavedState разделяется: appearance-only (до bindResources) +
position/bookmarks (после fingerprint). bindInspectedFingerprint становится
двухфазным: provisional (empty, skip validation) → re-bind (after production).

**Плюсы:** не требует KFB2IDX2 (build всегда производит, кеш ищется после
по произведённому fingerprint — но это значит build ВСЕГДА работает на
fp-miss, даже когда binidx cache alive → regression 11с→31с).

**Минусы:** regression на fp-miss+binidx-hit, глубокий reorder, высокий риск.
Не решает chicken-and-egg для cache lookup.

### Подход D: Skip hash unconditionally on fp cache miss (accept regression)

**Идея:** на fp cache miss, inspectFb2 всегда skip hash. BinaryDocument::open
с пустым fingerprint: loadCache не вызывается (нет пути) → build produces
fingerprint. 

**Поток:**
1. inspectFb2: fp cache MISS → skip hash → fingerprint_ = empty
2. bindResources: bindInspectedFingerprint(empty) → skip validation (provisional)
   binaryDocument(cancelled, empty cacheFile) → BinaryDocument::open empty:
     build(file, empty, stopped) → produces fingerprint (~31с)
3. Feed-back: producedFingerprint → state.digest → savedMatches → re-validate

**Regression:** fp-miss + binidx-hit: 11с → 31с (rebuild вместо cache load).
**Сложность:** средняя (5-6 файлов), но ordering dependency требует reorder.

**Вывод:** regression неприемлем для реалистичного сценария (17+ малых FB2).

## Рекомендация

**Подход A (KFB2IDX2 + identity-keyed cache)** — единственный без regression,
но сложный (8 файлов, формат кеша, reorder). Отложить реализацию до:
1. Компиляции в sandbox (нет Qt SDK сейчас — CI-only, iterate медленный)
2. Device-измерения 066a — перекрылся ли hash (~11с) с model work (~25с)?
   Если model work поглощает hash (pipelining), 066b не нужен.

**066a уже даёт UX-улучшение** (bar движется во время hash). 066b даёт
архитектурную экономию −11с, но только на cold open. Если 066a + model
pipelining достаточно, 066b можно отложить/отменить.

### Если реализовывать 066b (подход A), план:

**Шаг 1: BinaryIndex::build produces fingerprint** (fb2_binary_index.h/cpp)
- `build()`: `expected` может быть пустым → produce; непустой → verify (как сейчас)
- Строка 162: `if (!expected.isEmpty() && expected.size() != 64) return fail(Changed)`
- Строка 248: `if (!expected.isEmpty() && input.hash.result().toHex() != expected) return fail(Changed); fingerprint_ = expected.isEmpty() ? input.hash.result().toHex() : expected`
- Новый accessor: `QByteArray producedFingerprint() const { return fingerprint_; }`

**Шаг 2: KFB2IDX2 format** (fb2_binary_index.cpp saveCache/loadCache)
- Cache file: `KFB2IDX2` magic + stableIdentity(5×qint64) + fingerprint(64hex) +
  sourceSize + head/tail samples (2×64KB) + structure + entries + checksum
- loadCache validates by stableIdentity + samples (no fingerprint required)
- Naming: `fb2-index-<stableIdHash>` вместо `fb2-index-<fpHash>`
- Migration: KFB2IDX1 files swept as legacy (removeLegacySiblingCaches pattern)

**Шаг 3: BinaryDocument::open with empty fingerprint** (fb2_binary_document.h/cpp)
- `open()`: fingerprint может быть пустым (provisional)
- loadCache по stableIdentity (KFB2IDX2) — HIT: adopt fingerprint, skipReverification
- loadCache MISS: build(file, empty, stopped) → produces fingerprint
- saveCache под stableIdentity-derived path
- Новый accessor: `QByteArray producedFingerprint() const`

**Шаг 4: inspectFb2 skip hash on cold miss** (publication.h/publication_fb2.cpp)
- fp cache MISS → probe binary index cache по stableIdentity (через
  BinaryDocument или новый fb2::probeBinaryIndexCache)
  - HIT: adopt fingerprint from cache → skip hash
  - MISS: skip hash → fingerprint_ = empty (provisional)
- inspectedIdentity_ set (for skippedReverification in BinaryDocument)

**Шаг 5: Feed-back produced fingerprint** (local_resources.cpp, resource_cache.h/cpp,
  opening_job.cpp)
- BinaryAccess возвращает produced fingerprint
- bindInspectedFingerprint: provisional skip → re-bind after production
- split mergeSavedState: appearance-only (before bindResources) +
  position/bookmarks (after fingerprint known)
- state.digest set from producedFingerprint after binaryDocument open
- savedMatches, retainedHit, setDocumentCache deferred accordingly

**Шаг 6: Tests + diagnostics**
- Unit test: build with empty expected produces correct fingerprint
  (compare with build with known expected — must match)
- Unit test: KFB2IDX2 loadCache by identity, save/load roundtrip
- Unit test: inspectFb2 skip hash, feed-back fingerprint
- Diagnostic: `fingerprint_produced` flag in opening-phases
- Device: cold open timing (−11с expected), warm path unchanged

### Risk register

| Риск | Вероятность | Mitigation |
|---|---|---|
| KFB2IDX2 format bug → corrupt cache | средняя | fail-closed fallback к build from source |
| Reorder mergeSavedState → position loss | низкая | split appearance/position, test retained reopen |
| producedFingerprint feed-back race | низкая | binary document opened synchronously in bindResources |
| FAT stableIdentity collision | низкая | content samples в KFB2IDX2 (как fingerprint gate) |
| Нет компиляции в sandbox | высокий | CI-only iterate, тщательный code review |

## Альтернатива: отложить 066b

Если device-измерение 066a покажет, что hash (~11с) перекрывается model work
(~25с prepare+parse+paginate) через pipelining (inspection на worker thread,
model на engine thread), то 066b не нужен — latency уже hidden. 066a
достаточен. Решение после device-теста 066a.

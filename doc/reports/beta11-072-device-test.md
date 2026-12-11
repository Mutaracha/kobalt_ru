# Тест 072: 066b SHA-path — BinaryIndex produces fingerprint

**Сборка:** CI run `48571779888` (commit `35323c99`), SUCCESS
**Артефакт:** `Kobalt-ru-beta11-candidate-qt5-UNVERIFIED-35323c99...` (device пакет)
**Overlay:** `Kobalt-ru-beta11-reader-library-qt5-35323c99...`
**Run URL:** https://github.com/Mutaracha/kobalt_ru/actions/runs/48571779888
**Патч:** `072-sha-path-binary-index-fingerprint` (34-й в серии до консолидации → теперь **066-fb2-hash-skip**, 19-й)

> Скачайте артефакт `Kobalt-ru-beta11-candidate-qt5-UNVERIFIED-35323c99` и overlay
> `Kobalt-ru-beta11-reader-library-qt5-35323c99` со страницы CI run. Azure blob
> не доступен из sandbox — только вручную через GitHub UI или `gh run download`.

## Что делает 072

На холодном открытии большого raw FB2 (~203 МБ) файл читался+хешировался
**дважды**:

| Проход | Где | Что | Время (device) |
|---|---|---|---|
| 1 | `inspectFb2` (publication_fb2.cpp) | SHA256(len-prefix + content), 64KB chunks | ~11с |
| 2 | `BinaryIndex::build` (fb2_binary_index.cpp) | single-pass: read + tokenize XML + base64-decode + SHA256 (side effect) | ~31с scan |

Оба прохода читают весь файл целиком. Префикс длины идентичен (8 байт LE
uint64), поэтому fingerprint, произведённый build, **гарантированно совпадает**
с тем, что произвёл бы inspectFb2.

072: `BinaryIndex::build` **производит** fingerprint вместо отдельного hash в
inspectFb2. inspectFb2 skip'ает свой hash loop на cold fingerprint-cache miss
(только когда source — backing file, есть cache path, и размер > 32 МБ или
`KOBALT_FB2_BINARY=1`). Fingerprint остаётся пустым (provisional) пока binary
layer его не произведёт. `bindResources` adopt'ит произведённый fingerprint
(feed-back), persist'ит index cache и пишет fingerprint cache.

Экономия: **~11с** на холодном открытии — один read+hash вместо двух.

## Условия skip hash (проверить что не сломалось)

Skip срабатывает **только** когда ALL:
- source — backing file (`QFile`, не buffer)
- `fingerprintCachePath` не пустой (реальный opening flow, не прямой inspect)
- размер > `ResourceCache::budgetBytes` (32 МБ) **ИЛИ** `KOBALT_FB2_BINARY=1`

Малые FB2 (<32 МБ без env var) → hash работает как раньше (нет binary layer).
Прямой inspect без cache path → hash работает (нет binary layer).

## Подготовка

- Сохранить резервную копию `.adds/kobalt`.
- **Очистить кэши вручную** перед тестом: удалить всё в `.adds/kobalt/.cache/`
  (fingerprint records, binary index, cr3 cache). Это исключит миграцию
  KFB2IDX1 и гарантирует cold open.
- `normalize_text_colors=true` — не менять (настройка пользователя).
- `rendering_mode=hybrid` — не менять.
- Книги:
  - **Большой FB2 (203 МБ)** — Cat_Cat I/I1 или эквивалент. Для холодного
    открытия (главный сценарий).
  - **Свежий Hybrid FB2 без сохранённой позиции** — для retained reopen
    (regression check).

## P0

`source_commit` в `startup` начинается с `35323c99`.
Если `35323c9` — правильная сборка с 072. Если другая — старая сборка без 072.

## Блок A. Cold open — время первого открытия (главный сценарий)

**Цель:** проверить что hash skip срабатывает и экономит ~11с.

### A1. Cold open большого FB2

1. Очистить кэши (`rm -rf .adds/kobalt/.cache/*`)
2. Открыть большой FB2 (203 МБ) в Hybrid режиме
3. Дождаться полного открытия + `full-document-ready`

### ОЖИДАНИЕ:

- `opening-phases`: `fingerprint_record=none`, `fingerprint_compared=false`
  (gate miss — cold)
- `fingerprint-gate-detail`: `file_exists=false` (fingerprint cache пуст)
- `directory_hash_ms`: **~0** (hash skip! inspectFb2 не хешировал)
- `fb2-binary-index`: `index_build_ms` > 0, `index_build_scan_ms` > 0
  (build произвёл fingerprint как side effect)
- `model_load_ms` / `model_paginate_ms`: те же что раньше (slice rendering)

### Сравнение времени:

| Метрика | До 072 (404110c/e45432c) | С 072 (ожидание) |
|---|---|---|
| `directory_hash_ms` | ~11400 (full SHA256) | **~0** (skip) |
| `model_load_ms` | ~3300-5500 (slice) | ~3300-5500 (без изменений) |
| `model_paginate_ms` | ~2000 (slice 49pp) | ~2000 (без изменений) |
| Длительность open (start→end) | ~48с | **~37с** (−11с) |
| `full-document-ready` (start→ready) | ~78с | ~67с (−11с) |

✅ PASS: `directory_hash_ms` ~0, общая длительность ~37с (−11с от ~48с)
❌ FAIL: `directory_hash_ms` ~11000 (hash не skip'нулся), ~48с (без изменений)

### A2. Verify fingerprint cache written

После A1 — проверить `.cache` listing:

- `fb2-fingerprint-<slot>` существует и содержит `KFB2FP03` magic (v3)
- `fb2-index-<fp[0:16]>` существует (binary index persisted under produced fp)
- Имя `fb2-index-` должно совпадать с fingerprint в `fb2-fingerprint-` record

✅ PASS: оба файла созданы, fingerprint в имени совпадает с record
❌ FAIL: `fb2-fingerprint-` отсутствует (feed-back не записал cache)

## Блок B. Warm reopen — fingerprint gate HIT

**Цель:** проверить что после A1 (fingerprint cache записан) повторное открытие
попадает в gate HIT и не rebuild'ит index.

### B1. Warm reopen (сразу после A1)

1. Закрыть книгу (save)
2. Сразу переоткрыть ту же книгу

### ОЖИДАНИЕ:

- `opening-phases`: `fingerprint_record=v3`, `fingerprint_reused=true`,
  `fingerprint_compared=true` (gate HIT)
- `directory_hash_ms`: ~0 (gate adopted fingerprint, no hash)
- `fb2-binary-index`: `metadata_reused=true`, `verification_skipped=true`
  (inspection hashed this generation → binary layer skips re-verify)
- Длительность: ~0.6с (как в прошлых прогонах)

✅ PASS: gate HIT, reused=true, ~0.6с
❌ FAIL: gate miss (record=none), rebuild — fingerprint cache не записан или
identity не совпал

## Блок C. Retained reopen — regression check (B2)

**Цель:** проверить что 072 не сломал B2 fix (patch 069).

### C1. Retained reopen (no page turn)

1. Clear caches → открыть свежий Hybrid FB2 без сохранённой позиции
   (`slice=True`)
2. Дождаться `full-document-ready`
3. Закрыть книгу БЕЗ перелистывания
4. Retained reopen той же книги

### ОЖИДАНИЕ:

- `retained_book_hit=true`
- Footer показывает реальные страницы (не «Расчёт…»)
- `full-document-reset`: 0 событий
- Background `Full document` completed=True быстро (full_ preserved by 069)

✅ PASS: retained reopen без «Расчёт…» → B2 fix не сломан
❌ FAIL: «Расчёт…» на retained reopen → B2 regression (072 сломал 069)

## Блок D. Idle cache miss — regression check (B3)

**Цель:** проверить что 072 не сломал B3 диагностику (patch 071).

### D1. Idle + suspend → reopen

1. Открыть большой FB2, дождаться открытия, закрыть (save=true)
2. Подождать ≥130с idle (не открывать ничего) — устройство уйдёт в standby
3. Дождаться ≥4 suspend/resume циклов
4. Переоткрыть ту же книгу

### ОЖИДАНИЕ:

- Если cache выжил: `fingerprint_record=v3`, `document_cache_hit=true`,
  открытие ~0.6с
- Если cache потерян (B3): `fingerprint_record=none`,
  `fingerprint-gate-detail` срабатывает с `file_exists=false` (патч 071)
- Если B3 gate-miss: холодное открытие должно быть ~37с (072 skip),
  не ~50с (regression)

✅ PASS: либо cache выжил, либо B3 gate-miss с корректным
  `fingerprint-gate-detail` и временем ~37с
❌ FAIL: gate-miss без `fingerprint-gate-detail` (071 не установлен) ИЛИ
  gate-miss с ~50с (072 skip не сработал)

## Блок E. Small FB2 — regression check

**Цель:** проверить что малый FB2 (<32 МБ без env var) хеширует как раньше.

### E1. Cold open малого FB2

1. Очистить кэши
2. Открыть малый FB2 (<32 МБ, без `KOBALT_FB2_BINARY`)

### ОЖИДАНИЕ:

- `directory_hash_ms` > 0 (hash работает — нет binary layer для produce)
- `fingerprint_` non-empty (не provisional)
- `fb2-binary-index`: нет события (separateBinary=false)

✅ PASS: hash работает, fingerprint non-empty
❌ FAIL: `directory_hash_ms` ~0 (skip сработал неправильно), fingerprint empty

## Блок F. Saved state validation — changed book

**Цель:** проверить что fingerprint validation работает после produce.

### F1. Open → mutate → reopen

1. Очистить кэши → открыть большой FB2 (cold, 072 produces fingerprint)
2. Дождаться открытия, закрыть (save=true, position saved)
3. **Изменить файл** (добавить/удалить байт в конце)
4. Переоткрыть ту же книгу

### ОЖИДАНИЕ:

- `opening-phases`: `fingerprint_record=v3` (gate HIT по identity),
  но `document_cache_hit=false`
- Binary layer: `matchesSource` fail или build fail → fingerprint mismatch
- `savedMatches=false` → position/bookmarks discarded → открытие с начала
- `obsoletePosition=true` → `recoveredPosition=true` в output

✅ PASS: changed book → position discarded, открытие с начала
❌ FAIL: changed book → position applied (fingerprint validation пропущена)

## Итог

| Блок | Сценарий | Критерий PASS |
|---|---|---|
| A | Cold open большого FB2 | `directory_hash_ms` ~0, ~37с (−11с) |
| B | Warm reopen | gate HIT v3, reused=true, ~0.6с |
| C | Retained reopen (B2) | без «Расчёт…», full_ preserved |
| D | Idle+suspend (B3) | gate-detail работает, ~37с если miss |
| E | Small FB2 cold | hash работает, fingerprint non-empty |
| F | Changed book | position discarded, opened at start |

- **A PASS** → 072 работает, −11с cold open
- **B PASS** → feed-back записал fingerprint cache
- **C PASS** → 072 не сломал B2 fix (069)
- **D PASS** → 072 не сломал B3 diagnostics (071)
- **E PASS** → skip не сработал для малого FB2 (нет regression)
- **F PASS** → fingerprint validation работает после produce

## Что НЕ тестируется

- B5 (dom_version split) — latent, `DOM_VERSION_CURRENT=20260812=current`,
  не воспроизводится до будущего bump
- 066b Вариант 2 (KFB2IDX2 identity-keyed cache) — не реализован
  (отложен, regression сценарий узкий: 13+ малых FB2 вытесняют fp slot большого)

## Что искать в логах

```
opening-phases:
  fingerprint_record=none         ← cold gate miss (A)
  fingerprint_compared=false
  directory_hash_ms=0             ← 072 skip! (was ~11000)
  model_load_ms=~3300             ← unchanged

fingerprint-gate-detail:          ← patch 071 (A, D)
  file_exists=false               ← cold miss
  size=212896551
  drift_mt=0 drift_ct=0

fb2-binary-index:                 ← A (binary layer produces fp)
  success=true
  metadata_reused=false           ← cold build
  verification_skipped=false
  index_build_ms=~31000           ← scan + produce
  index_build_scan_ms=~28000

[after feed-back]
fb2-fingerprint-<slot> exists     ← A2 (cache written)
fb2-index-<fp[0:16]> exists       ← A2 (index persisted)

[reopen B]
opening-phases:
  fingerprint_record=v3           ← gate HIT
  fingerprint_reused=true
  directory_hash_ms=0             ← gate adopted
  model_load_ms=~400              ← warm

fb2-binary-index:
  metadata_reused=true            ← index cache HIT
  verification_skipped=true       ← inspection hashed this generation
```

## Загрузка логов

После теста — загрузить `dump.zip` (diagnostics + `.cache`) через
`Add files via upload` в `external/reports/35323c99/`.

## Связанные

- 066b design: `doc/reports/beta11-066b-design.md`
- B1 scope (066b): `doc/archive/beta11/beta11-b1-b2-b5-scope.md`
- 066a verdict: `doc/reports/beta11-066a-verdict.md`
- 069 device test (B2): `doc/reports/beta11-069-device-test.md`
- 071 gate diagnostics: `platforms/beta11/patches/071-fingerprint-gate-diagnostics.patch`

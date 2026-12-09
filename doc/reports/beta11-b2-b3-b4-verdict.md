# Вердикт B2+B3+B4: retained-reopen, idle cache miss, wasteful restyle

**Сборка:** CI run `48303534877` (commit `5131f8b3`, patch 067)
**Диагностика:** `external/reports/5131f8b3/diagnostics.zip` + `F4.zip` (commit `19b75cc`)
**Source_commit:** `5131f8b368c5c3596eecb553a023673fbd2bed45` ✅ P0 подтверждён
**13 открытий**, 6 startup events, 26 engine-work events

## Сводка

| Дефект | Статус | Открытие | Симптом |
|---|---|---|---|
| **B2** | **REPRODUCED** ✅ | retained reopen после slice=True cold | full_ сброшен, «Расчёт…» на reopen |
| **B3** | **REPRODUCED** ✅ | 130с idle + suspend (без ребута) | cache miss, full cold open |
| **B4** | **PASS (067)** ✅ | warm reopens | model_prepare=6-34ms, no wasteful restyle |
| **B5** | latent | — | DOM_VERSION=current, не воспроизводится |

## B2 — REPRODUCED: retained-reopen теряет готовый full_

### Timeline

```
OPEN #8 (17:53:28) — COLD, slice=True, saved_position=False:
  fb2-startup-plan: slice=True cache_hit=False saved_position=False
  opening-phases: retained_book_hit=False document_cache_hit=False
  model_prepare=571 model_paginate=1233

  Background full-document build:
    17:53:31.953  Full document START
    17:53:32.376  Full document end completed=False (first pass)
    17:53:34.813  Full document START (second pass)
    17:53:39.741  Full document end completed=True loaded_pages=44 ← FULL READY

CLOSE (17:53:48-51):
    exit-checkpoint saved=True, document-cache-save saved=True, book-close

OPEN #9 (17:53:55) — RETAINED REOPEN (3.6s after close):
  opening-phases: retained_book_hit=True document_cache_hit=False
  model_prepare_ms=-1 (retained layout)
  fingerprint_reused=True fingerprint_record=v3

  *** full_ RESET — background work runs AGAIN: ***
    17:53:57.201  Full document START
    17:53:57.202  Full document end completed=True (1ms — rebuilt)

  → full_ was dropped on retained reopen → B2 REPRODUCED
  → footer showed «Расчёт…» during rebuild
```

### Root cause (code analysis)

`prepareFullDocument()` (reader_source.cpp:2013):
```cpp
const auto key = fullDocumentKey(settingsState());
if (full_ && (key != fullKey_ || size_ != fullSize_))
    full_.reset();  // ← drops full_ when key or size mismatches
```

`fullDocumentReady()` (reader_source.cpp:1870):
```cpp
return full_ && fullSize_ == size_ && fullKey_ == fullDocumentKey(settingsState());
```

`openRetained()` (opening_job.cpp:287):
```cpp
engine->applyAppearance(kobalt::appearance::Patch(job.saved), job.size);
```

На retained reopen вызывается `applyAppearance(job.saved, job.size)`. Если
`job.size != fullSize_` (viewport diff) или `fullDocumentKey(settingsState()) != fullKey_`
(settings diff), `prepared=false` → full_ не adopted → позже `prepareFullDocument`
сбрасывает full_ → footer «Расчёт…» → background rebuild.

**Подозреваемые** (из scope doc):
1. `fullDocumentKey()` mismatch — non-idempotent normalization (067 fixed
   normalizeTextColors_, but other fields may differ)
2. `job.size vs fullSize_` — chrome-driven viewport difference
3. `settingsState()` drift — saved_position change (OPEN #8 had no position,
   OPEN #9 has saved position after close/save)

**Решающий шаг:** diagnostics-only патч (068): лог `fullKey_` vs
`fullDocumentKey(settingsState())`, `fullSize_` vs `size_`, per-field diff
на каждом retained open и каждом `prepareFullDocument` reset. Один device run
найдёт точный flipper.

### Примечание: full_ rebuild был быстрым (1ms)

Full document work на OPEN #9 завершился за 1ms (vs ~8с на OPEN #8). Это
значит что DOM был retained (engine shared), только pagination пересчитана.
Но footer всё равно показал «Расчёт…» в момент между reset и rebuild —
e-ink отрисовал статус.

## B3 — REPRODUCED: idle cache miss после suspend

### Timeline

```
OPEN #11 (17:58:19) — WARM reopen:
  document_cache_hit=True, fp_reused=True, model_prepare=34

CLOSE (17:58:25)

130с idle gap с множественными suspend/resume (БЕЗ ребута):
  17:58:28  standby-preparation
  17:59:00  kernel-suspend-result / standby-resumed
  18:00:00  kernel-suspend-result / standby-resumed
  18:00:22  kernel-suspend-result / standby-resumed
  18:00:35  kernel-suspend-result → open-start

OPEN #12 (18:01:41) — COLD open after 130с idle+suspend:
  document_cache_hit=False
  fp_reused=False fp_record=none drift=0
  dir_hash=10931 (full 11с hash!)
  model_paginate=21906 (full 22с repaginate!)

  → cache miss despite clean state, no reboot → B3 REPRODUCED
```

### F4 cache dump analysis

```
F4/.cache/:
  cr3cache.inx           105B  (1 entry, no clobber)
  fb2-fingerprint-a70c2fa4eb4131d7   168B  KFB2FP03 (large FB2)
  fb2-fingerprint-91fc89d8f990d5a1   168B  KFB2FP03 (hybrid FB2)
  fb2-index-8eb41817cafc4873         582747B
  8eb41817cafc-76c0c424.fb2.1ec737f2.0.cr3   308224B
```

inx: 1 запись (large FB2 only). Оба fingerprint v3. Binary index на месте.
Cache файл существует. Но на OPEN #12 `document_cache_hit=False` и
`fp_record=none` — gate не нашёл слот.

**Анализ:** F4 dump снят в 18:05 (после OPEN #12+#13). К моменту OPEN #12
(18:01:41) gate вернул `none` — либо stableIdentity не совпал после suspend
(timestamp drift), либо слот был отсутствовал и был создан холодным hash'ем.

**Отличие от B3 variant A (scope doc):** scope описывает 49с idle без suspend.
Здесь 130с idle **с suspend/resume циклами**. Suspend может менять file
timestamps (atime/ctime), вызывая stableIdentity drift. Drift healing (059i)
лечит только whole-hour quantum — sub-hour drift от suspend не лечится.

**Решающий шаг:** diagnostics патч: лог stableIdentity live vs stored на gate
consultation + drift fields когда `fp_record=none`. Проверить: меняет ли
suspend mtime/ctime файла.

### B3 variant A (49с idle без suspend): NOT reproduced

Gap 1 (106.7с, 1 suspend): `document_cache_hit=True` — cache выжил. Но здесь
был только 1 suspend цикл. Gap 2 (130.3с, multiple suspends): cache miss.
Различие: количество/длительность suspend циклов.

## B4 — PASS (067 fix works)

### Evidence

Warm reopens (document_cache_hit=True, dir_hash=0):
| Open | model_prepare_ms | model_paginate_ms |
|---|---|---|
| #4 | 34 | 11 |
| #6 | 20 | 12 |
| #9 | 6 | 23 |
| #10 | 6 | 23 |
| #11 | 6 | 23 |
| #13 | 6 | 22 |

`model_prepare_ms=6-34` — минимальный (container setup only, no restyle).
До 067, с `normalize_text_colors=true`, каждый warm reopen давал бы
`styled=true` → `model_prepare_ms` ~2500+ (full restyle + repaginate).

Retained reopen (#2): `model_prepare_ms=-1` (retained layout, engine open
не запускался) — корректно, styled flag не вычислялся.

**Вердикт B4:** 067 работает. `normalize_text_colors=true` больше не вызывает
wasteful restyle на warm reopen. Perf only — correctness не затронут.

## Итог по дефектам

| Дефект | Статус | Next step |
|---|---|---|
| B1 | 066a PASS, 066b отложен | — |
| **B2** | **REPRODUCED** | Diagnostics патч 068: fullKey_/fullSize_ vs live |
| **B3** | **REPRODUCED** | Diagnostics: stableIdentity drift после suspend |
| **B4** | **PASS (067)** | Принят, фикс работает |
| B5 | latent | Не воспроизводится (DOM_VERSION=current) |
| B6 | standing | 057 не device fix |

## Связанные

- Чек-лист: `doc/reports/beta11-b2-b3-b4-device-test.md`
- Scope: `doc/reports/beta11-b1-b2-b5-scope.md`
- B2/B3 root cause: `doc/reports/beta11-fb2-recount-rootcause.md`
- 066a verdict: `doc/reports/beta11-066a-verdict.md`
- 066b design: `doc/reports/beta11-066b-design.md`

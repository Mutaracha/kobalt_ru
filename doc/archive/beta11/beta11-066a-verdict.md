# Вердикт 066a: FB2 cold-open hash progress (latency hiding)

**Сборка:** CI run `48159566538` (commit `880c68b0`), SUCCESS
**Диагностика:** `external/reports/880c68b/dump.zip` (commit `7b7a8ce`)
**Source_commit:** `880c68b0e6f473fe01eae21a3d401beb90596016` ✅ P0 подтверждён
**Патч:** `066a-fb2-hash-progress` (теперь **064-fb2-hash-progress** после консолидации)

## Вердикт: PASS-066a ✅

Пользователь: «бар движется, хоть и не равномерно. но это не проблема, меня
устраивает. замираний или багов не заметил, поведение при запуске соответствует
ожидаемому.»

Все 6 блоков (C1–C6) + телеметрия (D) подтверждены логом.

## 9 открытий — полная карта

| # | UTC | Блок | dir_hash_ms | fp_record | fp_reused | fp_healed | drift | binidx | model_prepare | model_paginate | Итог |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 11:35:45 | **C1 cold large FB2** | 11283 | none | false | false | 0 | build 31500 (scan 31461+val 38) | 2912 | 21946 | ✅ hash ~11с, bar двигался |
| 2 | 11:37:13 | **C2 warm reopen** | 0 | v3 | true | false | 0 | cache 105ms, reused+skipped | 26 | 11 | ✅ мгновенно, gate HIT |
| 3 | 11:38:10 | **C3 post-reboot** | 0 | v3 | true | **true** | **-10800** | cache 115ms, reused+skipped | 2576 | 10 | ✅ gate healed, drift −3ч |
| 4 | 11:38:24 | (доп. warm) | 0 | v3 | true | false | 0 | cache 98ms, reused+skipped | 16 | 15 | ✅ мгновенно |
| 5 | 11:39:12 | **C4 cancel during hash** | 11680 | none | false | false | 0 | **cancelled** (index-build-3, 8326ms) | -1 | -1 | ✅ hash ran, cancel сработал |
| 6 | 11:39:25 | (reopen after cancel) | 0 | v3 | true | false | 0 | cancelled (8326ms) | -1 | -1 | warm, gate HIT, cancel |
| 7 | 11:39:36 | (reopen after cancel) | 0 | v3 | true | false | 0 | **build 31625** (fp-hit+binidx-miss) | 2365 | 22068 | ✅ нормальный ход после cancel |
| 8 | 11:40:44 | **C5 small FB2** | 63 | none | false | false | 0 | (нет binidx <32МБ) | 2571 | 4525 | ✅ малый FB2, hash 63ms |
| 9 | 11:41:29 | **C6 EPUB** | 0 | "" | false | false | 0 | (mode=full, EPUB pipeline) | — | — | ✅ EPUB без изменений |

## C1 — главное: bar движется во время hash

Opening #1 (cold large FB2, 203МБ):
- open-start: 11:35:45.538
- stage=0 (Content) percent=100: 11:35:57.964 — **12.4с** после старта
- directory_hash_ms=11283 — hash SHA256 полного контента
- Промежуточные 0–99% пошли в UI bar (пользователь подтвердил «бар движется»)
- Diagnostics логирует только границы stage (0 и 100), не каждый процент — это
  ожидаемо: opening-stage event = stage transition, не UI update

Полный cold open #1: ~70с (hash 11с + binidx build 31с + model 25с) —
совпадает с run118 A1 (69547ms). 066a не меняет время, только UX.

## C2 — warm reopen: мгновенно

Opening #2: dir_hash=0, fp_reused=true, fp_record=v3, binidx cache_ms=105
(reused+skipped). model_prepare=26, model_paginate=11. ~400мс. ✅

## C3 — post-reboot: gate healed

Opening #3: fp_reused=true, **fp_healed=true**, drift_mt=-10800, drift_ct=-10800
(−3ч). dir_hash=0 (no hash). binidx cache_ms=115 (reused+skipped). ~4с. ✅
Gate v3 пережил reboot, drift healed через content samples.

## C4 — cancel during hash: работает

Opening #5: dir_hash=11680 (hash ran ~11с до отмены), model=-1 (engine open
не запускался). fb2-binary-index: success=False, rejection=index-build-3
(Error::Cancelled). resource-inspection-rejected: generation-mismatch-or-cancelled.
Cancel сработал во время hash, нет crash. ✅

После cancel — reopen (#7): нормальный ход, model_prepare=2365,
model_paginate=22068. ✅

## C5 — малый FB2: без зависания

Opening #8: dir_hash=63 (hash 63ms — файл малый), fp_record=none,
model_prepare=2571, model_paginate=4525. Нет binary index (binidx gate 055
не срабатывает <32МБ). Бар не зависает (hash слишком короткий). ✅

## C6 — EPUB: без изменений

Opening #9: local-publication-inspection mode=full (EPUB pipeline, не
raw-head-only). fp_record="" (нет FB2 gate). dir_hash=0. ✅

## Кеш-состояние: чистое ✅

- `cr3cache.inx` 153B: 2 записи (`1a1dcdf...` EPUB + `84391a4...` FB2), no clobber
- 2 fingerprint файла: оба **KFB2FP03** (v3), 168B каждый
- 1 binary index: `fb2-index-8eb41817cafc4873` (582747B) — большой FB2
- 2 cr3 файла: 841728B (EPUB) + 706560B (FB2)
- Малый FB2: fingerprint v3 есть, binary index нет (<32МБ gate) — корректно

## Ошибки: 0 crash ✅

- 1 `resource-inspection-rejected` (11:39:25.750, generation-mismatch-or-cancelled) —
  это C4 cancel, ожидаемое поведение отменённого открытия, не баг
- 0 fatal/error/crash events
- 0 unexpected rejections

## Находка для 066b: fp-hit + binidx-miss сценарий подтверждён

Opening #7 (11:39:36, reopen после cancel+clear caches):
- **fp_reused=true** (fingerprint gate HIT, dir_hash=0 — inspect hash пропущен)
- **binidx metadata_reused=false** (binary index cache miss после Clear caches)
- binidx build_ms=31625 (~31с полный rebuild)

Это сценарий из design-документа 066b: fingerprint gate пропускает inspect
hash, но binary index cache отсутствует → полный rebuild. На этом открытии
066b ничего бы не изменил (fp gate уже пропустил hash). Но подтверждает что
binary index rebuild (31с) доминирует над inspect hash (11с) на cold open.

## B1: измерение перекрытия hash ↔ model

Cold open #1 timeline (строго последовательно, без перекрытия):

```
11:35:45  open-start
          ├── inspect hash     11283ms  (~11с)   ← 066a bar двигается здесь
11:35:57  stage=0 percent=100 (hash done)
          ├── binidx build     31500ms  (~31с)   scan=31461 + validate=38
11:36:29  fb2-binary-index done
          ├── model prepare     2912ms
          ├── model parse        194ms
          ├── model paginate   21946ms  (~22с)
11:36:55  stage=4 percent=100 (ready)
```

**Hash (11с) НЕ перекрывается** с binidx build (31с) или model (25с) —
строго последовательно. 066b сэкономил бы полные 11с на cold open.

## Итог по B1

| Подход | Статус | Эффект | Решение |
|---|---|---|---|
| 066a (latency hiding) | **PASS-066a, принят** ✅ | UX: bar двигается | Достаточно для UX |
| 066b (SHA-path) | design-документ | −11с cold open | **Отложить** — 066a принят, 066b сложный (8 файлов, KFB2IDX2), экономия 11с не перекрывается |

Пользователь удовлетворён 066a. 066b отложен до явного запроса на −11с
архитектурную экономию (design-документ готов в `doc/reports/beta11-066b-design.md`).

## Связанные

- Чек-лист теста: `doc/reports/beta11-066a-device-test.md`
- Scope B1: `doc/archive/beta11/beta11-b1-b2-b5-scope.md`
- 066b design: `doc/reports/beta11-066b-design.md`
- Block A verdict (run118): `doc/archive/beta11/beta11-run118-blocka-verdict.md`

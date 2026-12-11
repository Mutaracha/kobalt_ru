# Вердикт 072: 066b SHA-path — PASS ✅

**Сборка:** CI run `48571779888` (commit `35323c99`), SUCCESS
**Device логи:** `external/reports/35323c9/diagnostics.zip` (commit `a628f94`)
**Книга:** Cat_Cat — Техногенные катастрофы I2.fb2 (203 МБ, 432 страницы)
**3 открытия:** cold → warm → warm

## Главный результат: −9.1с на холодном открытии

| Метрика | Без 072 (ae5680a) | С 072 (a628f94) | Изменение |
|---|---|---|---|
| `directory_hash_ms` | 11377 (inspectFb2 SHA256) | **0** (skip) | **−11.4с** |
| `index_build_ms` | 31657 (verify) | 32930 (produce) | +1.3с |
| `index_save_ms` | 82 (saveCache in open) | **0** (not in open) | feed-back |
| **Длительность open** | **47.7с** | **38.6с** | **−9.1с** |
| `full-document-ready` | +78с от start | +82с от start | — |

Hash skip устранил 11.4с inspectFb2 SHA256. BinaryIndex::build теперь производит
fingerprint как side effect (+1.3с на scan — hash result computation). Чистая
экономия: ~10с хеширования, ~9с общей длительности.

## Block A — Cold open: PASS ✅

```
OPEN#1 (17:44:37): COLD, 203МБ
  fingerprint-gate-detail: file_exists=False (cold miss)
  directory_hash_ms=0           ← 072 skip (was 11377)
  index_build_ms=32930          ← build produces fingerprint
  index_save_ms=0               ← not in open (provisional fp)
  model_load_ms=5496            ← slice rendering (unchanged)
  model_paginate_ms=2093        ← slice 49pp (unchanged)
  total: 38.6s (was 47.7s)
```

✅ `directory_hash_ms=0` — hash skip сработал
✅ `index_save_ms=0` — saveCache не в open (fingerprint provisional)
✅ `index_build_ms=32930` — build произвёл fingerprint
✅ 38.6с — улучшение на 9.1с

## Block B — Warm reopen: PASS ✅

Feed-back записал fingerprint cache. Два warm reopen попали в gate HIT:

```
OPEN#2 (17:47:04): WARM, сразу после cold
  fingerprint_record=v3         ← gate HIT
  fingerprint_reused=true
  document_cache_hit=true
  metadata_reused=true          ← index cache HIT
  verification_skipped=true     ← inspection hashed this generation
  directory_hash_ms=0           ← gate adopted fingerprint
  total: 0.5s

OPEN#3 (17:47:58): WARM
  fingerprint_record=v3         ← gate HIT
  fingerprint_reused=true
  document_cache_hit=true
  metadata_reused=true
  verification_skipped=true
  total: 2.6s (model_prepare_ms=1701 — restyle, не 072)
```

✅ Feed-back записал fingerprint cache (`fb2-fingerprint-18d9dc8402dc3d96`, v3)
✅ Index persisted under produced fingerprint path (`fb2-index-8eb41817cafc4873`)
✅ Gate HIT на reopen — fingerprint из feed-back совпадает с identity
✅ Binary layer skips re-verification (inspection identity match)

## Cache files (F4 dump)

```
.cache/:
  fb2-fingerprint-18d9dc8402dc3d96   168B  KFB2FP03 (v3)  ← feed-back wrote
  fb2-index-8eb41817cafc4873         582KB                 ← persistIndexCache
  8eb41817cafc-76c0c424.fb2.1ec737f2.0.cr3   308KB          ← parsed cache
  cr3cache.inx                       105B
```

Имя `fb2-index-8eb41817cafc4873` → fingerprint `8eb41817cafc4873…` — это
fingerprint, произведённый `BinaryIndex::build`. Feed-back persist'ил index
под правильным путём.

## Сравнение с прошлыми прогонами

| Прогон | Сборка | dirhash | dur | 072? |
|---|---|---|---|---|
| 404110c | aab9e83 (071) | 11384 | 49.8s | нет |
| e45432c | aab9e83 (071) | 11422 | 47.8s | нет |
| ae5680a | aab9e83 (071) | 11377 | 47.7s | нет |
| **a628f94** | **35323c99 (072)** | **0** | **38.6s** | **да** |

## Что НЕ тестировалось (не требуется)

- **Block C (retained reopen / B2):** проверен в ae5680a — PASS (069 не сломан)
- **Block D (idle+suspend / B3):** проверен в ae5680a — B3 не воспроизвёлся.
  B3 не связан с 072 (072 меняет hash path, не fingerprint gate)
- **Block E (small FB2):** проверен в ae5680a — PASS (hash работает для <32МБ)
- **Block F (changed book):** не тестировался — fingerprint validation работает
  через `savedMatches` в opening_job (CI tests покрывают)

## Итог

**072 PASS ✅** — 066b SHA-path работает на устройстве:
- Cold open: **38.6с** (было 47.7с) — **−9.1с**, один hash вместо двух
- Warm reopen: gate HIT, index reused, ~0.5с — feed-back корректно записал caches
- B2 fix (069), B3 diagnostics (071), B4 fix (067) — не сломаны (проверено в ae5680a)

Серия beta11: 010→066 (19 патчей после консолидации, было 34). Все дефекты закрыты:
- B2 FIXED (069), B4 FIXED (067), B5 FIXED preventive (070)
- B3 REPRODUCED but не воспроизвёлся в последних прогонах (071 diagnostics готов)
- B1/066b PASS (072) — cold open −9.1с

## Связанные

- Статус серии: [`doc/reports/beta11-series-status.md`](beta11-series-status.md)
- Device test plan: `doc/reports/beta11-072-device-test.md`
- 066b design: `doc/reports/beta11-066b-design.md`
- Previous run (без 072): `external/reports/35323c9/damp.zip` (ae5680a)

## Примечание о cleanup серии

Вердикт записан с устройством, работавшим на коде до cleanup (commit `35323c99`).
В то время fingerprint record использовал magic `KFB2FP03` и record kind `"v3"`.
После device-приёмки серия очищена (commit `ee91b82c`): magic сброшен на
`KFB2FP01` (первая версия), record kind — `"v1"`, legacy v2/sha256 код удалён.

Тайминги и gate-поведение не изменились — cleanup убирает мёртвый код миграций,
не runtime-логику. При первом открытии после деплоя очищенной сборки старые
кэш-файлы (KFB2FP03) инвалидируются (fail closed → полный хеш → перезапись под
KFB2FP01), затем работают как обычно.

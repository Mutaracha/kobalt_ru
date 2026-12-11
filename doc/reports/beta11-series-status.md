# Beta11 — статус серии патчей

**Состояние: серия готова.** 19 патчей (010→066), все device-приёмки PASS.
Последняя проверка устройства — вердикт hash-skip (commit `a840069`).

## Серия

| Параметр | Значение |
|---|---|
| Upstream | `9f74370fb41571bc3a338cf979699077067d9c0d` (v1.0-beta.11) |
| Fork base | `65d656cb5058d3af2a905b99823e84083392e92e` (beta10 accepted) |
| Патчей | 19 (010 → 066) |
| Реестр | `platforms/beta11/series.json` |
| CI | `Beta11 migration` workflow (audit + safety + Qt5 gates) |

Полный список патчей с SHA256 и scope — в [`series.json`](../../platforms/beta11/series.json).
Воспроизведение: [`platforms/beta11/README.md`](../../platforms/beta11/README.md).

## Консолидация

Изначальная серия из 34 патчей (010→072) консолидирована в 19 (010→066) для
поддерживаемости. Эволюционные патчи FB2-цепочки объединены в финальные слои:

| Было (34) | Стало (19) | Что вошло |
|---|---|---|
| 057 + 058 | **057** fb2-persistent-index | process-local memo → disk cache |
| 059 + 059a + 059b | **058** fb2-worker-inspection | preload + preflight + authorized generation |
| 059d + 059e | **059** fb2-opening-phases | feedback caption added then dropped; split stays |
| 059f + 059g + 059h + 059i | **060** fb2-fingerprint-gate | gate + slots + cache home + drift healing |
| 059c + 061 + 062 | **061** fb2-telemetry | diagnostic reasons + gate + import timing |
| 060-build-integration | **062** build-integration | renumbered |
| 063 + 064 + 065 | **063** fb2-search-pre-full | marker + block + in-progress message |
| 066a | **064** fb2-hash-progress | renumbered |
| 067 + 068 + 069 + 070 | **065** fb2-defect-fixes | B4 + B2 diag + B2 fix + B5 |
| 071 + 072 | **066** fb2-hash-skip | B3 diag + 066b hash skip |

Патчи 010–056 остались без изменений. Все 19 патчей применяются чисто от upstream base.

## Device-приёмка

Проверки выполнялись на промежуточных патчах до консолидации. Код идентичен —
консолидация объединяет диффы без изменения результирующего исходника.

| Проверено | Что | Вердикт | Файл |
|---|---|---|---|
| hash-skip (was 072) | Cold open 203МБ, warm reopen, feed-back caches | **PASS** — cold 38.6с (−9.1с), warm 0.5с | [`072-verdict`](beta11-072-verdict.md) |
| hash-progress (was 066a) | Hash progress bar, gate-hit timing | **PASS** | [`066a-verdict`](beta11-066a-verdict.md) |
| B2 fix (was 069) | Retained reopen без Расчёт… | **PASS** — full_ preserved | [`069-verdict`](beta11-069-verdict.md) |

Книга тестирования: Cat_Cat — Техногенные катастрофы I2.fb2 (203 МБ, 432 страницы).

## Дефекты (все закрыты)

| Дефект | Патч (консолидированный) | Результат |
|---|---|---|
| B1: cold open замерзает на SHA-256 | 064 + 066 | FIXED — progress bar + hash skip |
| B2: Расчёт… при retained reopen | 065 | FIXED — full_ preserved through rebind |
| B3: fingerprint cache miss после suspend | 066 | NOT REPRODUCED; diagnostics готовы |
| B4: лишний restyle при normalize_text_colors | 065 | FIXED — member comparison |
| B5: domVersion split (latent) | 065 | FIXED preventive — field presence check |
| B11-LARGE-FB2: большая FB2 не открывается | 055–066 | CLOSED — native binary reader + index + gate |
| Standby во время full count | 035 | CLOSED — engine-busy gate |
| USB interception gap | 063 | FIXED — interception-ready marker |

Расследования дефектов архивированы: [`doc/archive/beta11/`](../archive/beta11/).

## Архитектура FB2 (патчи 020–066)

1. **Binary reader** (020, 055) — нативный FB2 без конвертации в EPUB
2. **Persistent index** (057) — bounded disk cache бинарных метаданных
3. **Worker inspection** (058) — preload fingerprint, preflight head recognition, authorized generation
4. **Opening phases** (059) — read/hash split в opening-phases telemetry
5. **Fingerprint gate** (060) — identity-gated fingerprint reuse: skip hash если файл не изменился
   - Record magic: `KFB2FP01`, record kind: `\"v1\"`, index magic: `KFB2IDX1`
   - Per-book slots in document cache directory, bounded pruning
   - Drift healing: FAT-family reboot drift heals through head/tail samples
6. **Telemetry** (061) — gate decision + import phase timing + diagnostic reasons
7. **Search pre-full** (063) — block search in pre-full Hybrid, in-progress message
8. **Hash progress** (064) — progress bar для cold SHA-256
9. **Defect fixes** (065) — B2 (full_ preserved), B4 (normalize restyle), B5 (domVersion)
10. **Hash skip** (066) — BinaryIndex::build производит fingerprint как side effect;
    inspectFb2 пропускает SHA-256 на cold miss. B3 diagnostics.

## Cleanup серии (commit `ee91b82c`)

После device-приёмки серия очищена от legacy/migration кода:

- Fingerprint record: `KFB2FP03` → `KFB2FP01` (первая версия)
- Record kind: `\"v3\"` → `\"v1\"`
- Удалён MagicV2/`KFB2FP02` и весь v2 handling
- Удалён `removeLegacySiblingCaches` (код и тесты)
- Удалён legacy sha256 path в `opening_job.cpp` (~40 строк)
- Упрощён `savedMatches` (без sha256 key checks)

Runtime-эффект: одноразовый invalidate кэша при первом открытии (KFB2FP03→KFB2FP01),
затем KFB2FP01 работает как обычно. Тайминги идентичны.

## Финальные логи устройства

| Папка | Сборка | Назначение |
|---|---|---|
| `external/reports/35323c9/` | 35323c99 | Финал: `diagnostics.zip` (PASS) + `damp.zip` (pre-hash-skip baseline) |
| `external/reports/aab9e83/` | aab9e83 | Baseline для сравнения |
| `external/reports/880c68b/` | 880c68b | hash-progress device dump |
| `external/reports/b872f7a5/` | b872f7a5 | B2 fix device diagnostics |

Исторические прогоны архивированы: `external/reports/archive/`.

## Действующие документы

- [`platforms/beta11/README.md`](../../platforms/beta11/README.md) — воспроизведение серии
- [`platforms/beta11/series.json`](../../platforms/beta11/series.json) — реестр патчей
- [`FB2_FORK_PLAN.md`](../../FB2_FORK_PLAN.md) — план работ
- [`beta11-072-verdict.md`](beta11-072-verdict.md) — финальный вердикт (код теперь в 066)
- [`beta11-066b-design.md`](beta11-066b-design.md) — дизайн hash-skip (код теперь в 066)
- [`doc/archive/README.md`](../archive/README.md) — навигация по архиву

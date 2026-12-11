# Beta11 — статус серии патчей

**Состояние: серия готова.** 7 патчей (010→070), все device-приёмки PASS.
Последняя проверка устройства — вердикт hash-skip (commit `a840069`).

## Серия

| Параметр | Значение |
|---|---|
| Upstream | `9f74370fb41571bc3a338cf979699077067d9c0d` (v1.0-beta.11) |
| Fork base | `65d656cb5058d3af2a905b99823e84083392e92e` (beta10 accepted) |
| Патчей | 7 (010 → 070) |
| Реестр | `platforms/beta11/series.json` |
| CI | `Beta11 migration` workflow (audit + safety + Qt5 gates) |

Полный список патчей с SHA256 и scope — в [`series.json`](../../platforms/beta11/series.json).
Воспроизведение: [`platforms/beta11/README.md`](../../platforms/beta11/README.md).

## Эволюция серии

| Этап | Патчей | Что |
|---|---|---|
| Исходная серия | 34 (010→072) | Эволюционная разработка, device-приёмка |
| Консолидация 1 | 19 (010→066) | Объединение эволюционных патчей FB2-цепочки |
| **Консолидация 2** | **7 (010→070)** | **Логическое объединение по областям, удаление superseded code** |

Финальное дерево исходников байт-в-байт идентично всем предыдущим версиям серии.

## Логическое разделение (7 патчей)

| # | Патч | Область | Из чего собран |
|---|---|---|---|
| 1 | 010-ru-localization | Локализация | RU strings, шрифты, locale tests |
| 2 | 020-fb2-engine-core | Движок FB2/comics | publication + engine + session (020+030+034) |
| 3 | 030-reader-ui | UI и reader | standby + controls + presentation (035+040+050) |
| 4 | 040-fb2-binary-access | Бинарный доступ | reader + checkpoint + index + worker (055–058) |
| 5 | 050-fb2-gate-telemetry | Gate и телеметрия | phases + gate + telemetry (059–061) |
| 6 | 060-build-integration | Сборка | CMake/packaging/CI |
| 7 | 070-fb2-optimizations | Оптимизации и fixes | search + hash + fixes + skip (063–066) |

### Удалённый superseded code

При объединении групп `git diff` показывает только финальное состояние —
промежуточный код, добавленный и позже заменённый, автоматически исчезает:

| Группа | Было строк | Стало | Удалено | Что убрано |
|---|---|---|---|---|
| 040 binary-access | 2752 | 2198 | 554 | process-local memo (057, заменён disk cache 058) |
| 050 gate-telemetry | 2163 | 1828 | 335 | промежуточные состояния gate/telemetry |
| 070 optimizations | 966 | 924 | 42 | промежуточные состояния hash path |
| **Итого** | | | **931** | |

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

| Дефект | Патч | Результат |
|---|---|---|
| B1: cold open замерзает на SHA-256 | 070 | FIXED — progress bar + hash skip |
| B2: Расчёт… при retained reopen | 070 | FIXED — full_ preserved through rebind |
| B3: fingerprint cache miss после suspend | 070 | NOT REPRODUCED; diagnostics готовы |
| B4: лишний restyle при normalize_text_colors | 070 | FIXED — member comparison |
| B5: domVersion split (latent) | 070 | FIXED preventive — field presence check |
| B11-LARGE-FB2: большая FB2 не открывается | 020–070 | CLOSED — native binary reader + index + gate |
| Standby во время full count | 030 | CLOSED — engine-busy gate |
| USB interception gap | 070 | FIXED — interception-ready marker |

Расследования дефектов архивированы: [`doc/archive/beta11/`](../archive/beta11/).

## Архитектура FB2

1. **Engine core** (020) — publication resources, FB2/comics engine, session/Hybrid lifecycle
2. **Binary access** (040) — streaming binary reader, parsed DOM checkpoint, persistent disk index, worker inspection
   - Persistent index supersedes process-local memo (superseded code removed)
3. **Fingerprint gate** (050) — identity-gated hash skip
   - Record magic: `KFB2FP01`, record kind `"v1"`, index magic `KFB2IDX1`
   - Per-book slots in document cache directory, bounded pruning
   - Drift healing: FAT-family reboot drift heals through head/tail samples
   - Telemetry: gate decision record, import-phase timings, diagnostic reasons
4. **Optimizations** (070) — hash skip (BinaryIndex::build produces fingerprint as side effect),
   search pre-full, hash progress bar, defect fixes (B2/B4/B5), B3 diagnostics
   - Cold open: 38.6с (was 47.7с, −9.1с)

## Cleanup серии

После device-приёмки серия очищена от legacy/migration кода:

- Fingerprint record: `KFB2FP03` → `KFB2FP01` (первая версия)
- Record kind: `"v3"` → `"v1"`
- Удалён MagicV2/`KFB2FP02` и весь v2 handling
- Удалён `removeLegacySiblingCaches` (код и тесты)
- Удалён legacy sha256 path в `opening_job.cpp` (~40 строк)
- Упрощён `savedMatches` (без sha256 key checks)

Runtime-эффект: одноразовый invalidate кэша при первом открытии (KFB2FP03→KFB2FP01),
затем KFB2FP01 работает как обычно. Тайминги идентичны.

## Финальные логи устройства

| Папка | Сборка | Назначение |
|---|---|---|
| `external/reports/35323c9/` | 35323c99 | Финал: `diagnostics.zip` (PASS) + `damp.zip` (baseline) |
| `external/reports/aab9e83/` | aab9e83 | Baseline для сравнения |
| `external/reports/880c68b/` | 880c68b | hash-progress device dump |
| `external/reports/b872f7a5/` | b872f7a5 | B2 fix device diagnostics |

Исторические прогоны архивированы: `external/reports/archive/`.

## Действующие документы

- [`platforms/beta11/README.md`](../../platforms/beta11/README.md) — воспроизведение серии
- [`platforms/beta11/series.json`](../../platforms/beta11/series.json) — реестр патчей
- [`FB2_FORK_PLAN.md`](../../FB2_FORK_PLAN.md) — план работ
- [`beta11-072-verdict.md`](beta11-072-verdict.md) — финальный вердикт (код теперь в 070)
- [`beta11-066b-design.md`](beta11-066b-design.md) — дизайн hash-skip (код теперь в 070)
- [`doc/archive/README.md`](../archive/README.md) — навигация по архиву

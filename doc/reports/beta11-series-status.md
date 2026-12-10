# Beta11 — статус серии патчей

**Состояние: серия готова.** 34 патча (010→072), все device-приёмки PASS.
Последняя проверка устройства — вердикт 072 (commit `a840069`).

## Серия

| Параметр | Значение |
|---|---|
| Upstream | `9f74370fb41571bc3a338cf979699077067d9c0d` (v1.0-beta.11) |
| Fork base | `65d656cb5058d3af2a905b99823e84083392e92e` (beta10 accepted) |
| Патчей | 34 (010 → 072) |
| Реестр | `platforms/beta11/series.json` |
| CI | `Beta11 migration` workflow (audit + safety + Qt5 gates) |

Полный список патчей с SHA256 и scope — в [`series.json`](../../platforms/beta11/series.json).
Воспроизведение: [`platforms/beta11/README.md`](../../platforms/beta11/README.md).

## Device-приёмка

| Патч | Что проверено | Вердикт | Файл |
|---|---|---|---|
| 072 (066b) | Cold open 203МБ, warm reopen, feed-back caches | **PASS** — cold 38.6с (−9.1с), warm 0.5с | [`072-verdict`](beta11-072-verdict.md) |
| 066a | Hash progress bar, gate-hit timing | **PASS** | [`066a-verdict`](beta11-066a-verdict.md) |
| 069 (B2) | Retained reopen без Расчёт… | **PASS** — full_ preserved | [`069-verdict`](beta11-069-verdict.md) |

Книга тестирования: Cat_Cat — Техногенные катастрофы I2.fb2 (203 МБ, 432 страницы).

## Дефекты (все закрыты)

| Дефект | Патч | Результат |
|---|---|---|
| B1: cold open замерзает на SHA-256 | 066a + 072 | FIXED — progress bar + hash skip |
| B2: Расчёт… при retained reopen | 069 | FIXED — full_ preserved through rebind |
| B3: fingerprint cache miss после suspend | 071 | NOT REPRODUCED в последних прогонах; diagnostics готовы |
| B4: лишний restyle при normalize_text_colors | 067 | FIXED — member comparison |
| B5: domVersion split (latent) | 070 | FIXED preventive — field presence check |
| B11-LARGE-FB2: большая FB2 не открывается | 055–072 | CLOSED — native binary reader + index + gate |
| Standby во время full count | 035 | CLOSED — engine-busy gate |
| USB interception gap | 063 | FIXED — interception-ready marker |

Расследования дефектов архивированы: [`doc/archive/beta11/`](../archive/beta11/).

## Архитектура FB2 (патчи 020–072)

1. **Binary reader** (020, 055) — нативный FB2 без конвертации в EPUB
2. **Persistent index** (057→058) — bounded disk cache бинарных метаданных
3. **Identity gate** (059f→059i) — fingerprint reuse: skip hash если файл не изменился
   - Record magic: `KFB2FP01`, record kind: `"v1"`, index magic: `KFB2IDX1`
   - Drift healing: FAT-family reboot drift heals through head/tail samples
4. **Hash skip** (072/066b) — BinaryIndex::build производит fingerprint как side effect;
   inspectFb2 пропускает SHA-256 на cold miss
5. **Telemetry** (061, 062) — gate decision + import phase timing в opening-phases

## Cleanup серии (commit `ee91b82c`)

После device-приёмки серия очищена от legacy/migration кода:

- Fingerprint record: `KFB2FP03` → `KFB2FP01` (первая версия)
- Record kind: `"v3"` → `"v1"`
- Удалён MagicV2/`KFB2FP02` и весь v2 handling
- Удалён `removeLegacySiblingCaches` (код и тесты)
- Удалён legacy sha256 path в `opening_job.cpp` (~40 строк)
- Упрощён `savedMatches` (без sha256 key checks)

Все 34 патча проверены: применяются чисто от upstream base через 072.
Runtime-эффект: одноразовый invalidate кэша при первом открытии (KFB2FP03→KFB2FP01),
затем KFB2FP01 работает как обычно. Тайминги идентичны.

## Финальные логи устройства

| Папка | Сборка | Назначение |
|---|---|---|
| `external/reports/35323c9/` | 35323c99 (072) | Финал: `diagnostics.zip` (072 PASS) + `damp.zip` (pre-072 baseline) |
| `external/reports/aab9e83/` | aab9e83 (071) | 071 baseline для сравнения |
| `external/reports/880c68b/` | 880c68b (066a) | 066a device dump |
| `external/reports/b872f7a5/` | b872f7a5 (069) | 069 device diagnostics |

Исторические прогоны архивированы: `external/reports/archive/`.

## Действующие документы

- [`platforms/beta11/README.md`](../../platforms/beta11/README.md) — воспроизведение серии
- [`platforms/beta11/series.json`](../../platforms/beta11/series.json) — реестр патчей
- [`FB2_FORK_PLAN.md`](../../FB2_FORK_PLAN.md) — план работ
- [`beta11-072-verdict.md`](beta11-072-verdict.md) — финальный вердикт
- [`beta11-066b-design.md`](beta11-066b-design.md) — дизайн 072/066b
- [`doc/archive/README.md`](../archive/README.md) — навигация по архиву

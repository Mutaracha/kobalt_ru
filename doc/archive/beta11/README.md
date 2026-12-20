# Архив beta11 — исторические отчёты

Не действующие инструкции. Сохранены для ссылок и истории. Финальное состояние серии
описано в `beta11-series-status.md` (здесь); device-приёмка — в вердиктах здесь же
(`beta11-066a-verdict`, `beta11-069-verdict`, `beta11-072-verdict`).
2026-12-20 сюда же перенесены patch-series-журнал, beta11-чеклисты и beta11-ревью
из `doc/reports/` и `doc/reviews/` — группа beta11 целиком в архиве.

Не переносить pending/accepted/next из этих отчётов в текущий план: задачи закрыты,
fixes включены в патчи 010–072.

## Категории

### Расследование дефектов B1–B5 (закрыты патчами 067–072)

- `beta11-b1-b2-b5-scope.md` — область дефектов большой FB2
- `beta11-b2-rootcause.md` — B2: dropSideDocuments сбрасывал full_
- `beta11-b2-b3-b4-device-test.md` — протокол проверки B2/B3/B4
- `beta11-b2-b3-b4-verdict.md` — вердикты B2/B3/B4
- `beta11-fb2-recount-rootcause.md` — Расчёт… при retained reopen
- `beta11-large-fb2-device-3460536.md` — первичный разбор crash большой FB2
- `beta11-large-fb2-roadmap.md` — план работ по большой FB2 (выполнен)
- `beta11-large-fb2-source-review.md` — аудит исходников для большой FB2
- `beta11-separate-crashes-3460536.md` — отдельные crash-логи
- `beta11-crash-53cd563b-e1846aa2.md` — crash при загрузке шрифтов

### Проверки устройства по прогонам (superseded вердиктом 072)

- `beta11-run110-device-handoff.md` … `beta11-run119-063-device-handoff.md` —
  device handoff и вердикты по прогонам 110–119
- `beta11-device-046b3aac-review.md` — обзор сборки 046b3aa
- `beta11-device-background-23e32eb.md` — фоновая работа 23e32eb
- `beta11-post-a5fe3e5-audit.md` — пост-аудит a5fe3e5
- `beta11-fb2-device-*.md` — device-проверки по commit-хэшам (03ed6e6, 57c7925,
  5ff7573, 9e84d08, b46a8fd, bf8eddc, d2e1349, ee4aaae, f17c339)

### Дизайн патчей (включены в серию 010–072)

- `beta11-fb2-binary-separation.md` — 055/020 binary reader
- `beta11-fb2-close-checkpoint.md` — 056 checkpoint
- `beta11-fb2-index-memo.md` — 057 process-local memo
- `beta11-fb2-persistent-index.md` — 058 disk cache
- `beta11-fb2-preload-inspection.md` — 059 preload
- `beta11-fb2-worker-preflight.md` — 059a head recognition
- `beta11-fb2-authorized-generation.md` — 059b authorized generation
- `beta11-fb2-diagnostic-reasons.md` — 059c diagnostic reasons
- `beta11-fb2-opening-feedback.md` — 059d opening feedback
- `beta11-fb2-opening-standard.md` — 059e standard loader
- `beta11-fb2-identity-gate.md` — 059f identity gate
- `beta11-fb2-native-binary-index.md` — binary index design
- `beta11-fb2-reader-integration.md` — reader integration
- `beta11-fb2-label-scope.md` — FB2 label scope
- `beta11-062-import-telemetry-scope.md` — 062 import telemetry

### Standby / сон / interception (закрыты)

- `beta11-automatic-standby-5e0008e.md` — автоматический standby (closed)
- `beta11-standby-count-regression.md` — 035 standby regression
- `beta11-suspend-decision-diagnostics.md` — suspend diagnostics
- `beta11-usb-interception-gap.md` — 063 USB interception (fixed)

### Перенесено из doc/reports и doc/reviews (2026-12-20)

- Статус и device-протоколы серии: `beta11-series-status.md`,
  `beta11-device-test-checklist.md`, `beta11-066a-device-test.md` /
  `beta11-066a-verdict.md`, `beta11-066b-design.md`,
  `beta11-068-device-test.md`, `beta11-069-device-test.md` /
  `beta11-069-verdict.md`, `beta11-072-device-test.md` /
  `beta11-072-verdict.md`
- Ревью: `beta11-conflict-review.md`, `beta11-fb2-epub-audit.md`,
  `beta11-fb2-hybrid-audit.md`, `beta11-translation-review.md`
- Журнал патчей: [`patch-series/`](patch-series/) — история патчей 020–074,
  inventory/summary, чеклист апгрейда, обзоры рефакторингов

## Связанные

- Актуальный статус серии: [`beta11-series-status.md`](beta11-series-status.md)
- Device-приёмка 072: [`beta11-072-verdict.md`](beta11-072-verdict.md)
- Архивные логи устройства: [`external/reports/archive/`](../../../external/reports/archive/)
- Предыдущий архив: [`doc/archive/README.md`](../README.md)

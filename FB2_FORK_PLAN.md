# kobalt_ru — актуальный план работ

Единственная активная очередь. Решения: [doc/fork-decisions.md](doc/fork-decisions.md).
Исторические pending/blocked вынесены в [срез прежнего плана](doc/archive/beta11-plan-before-device-acceptance.md)
и не являются текущими блокерами.

## Текущий checkpoint

beta11 upstream9f74370fb41571bc3a338cf979699077067d9c0d, patch-only repository;
профили beta10/beta11 закреплены в upstream.lock.json. Установленный runtime
**53cd563b48a11aa4d43e90ba0844a20e1868a026 / build100079**.
[CI47348113473](https://github.com/Mutaracha/kobalt_ru/actions/runs/47348113473)
SUCCESS: scoped native, audit/safety, Qt5 compile/package; не полный upstream suite.
Последующее обновление документов — не новая сборка.

## Закрыто в текущем цикле

| Задача | Статус и основание |
|---|---|
| FB2 нижние сноски: индекс, текст, inline и отступ | **done / device accepted**. Пользователь проверил три прежних примера и подтвердил работу. Реализация100079: текст0.64rem, индекс0.512rem, CSS-отступ; EPUB не менялся, новая версия кэша не вводилась. [Разбор и приёмка](doc/reports/beta11-device-046b3aac-review.md). |
| Автоматический standby при длительной работе / задержка full count | **done / no longer reproduces, user confirmed**. В новом прогоне запрос во время Full document получил engine-busy/false, suspend внутри работы отсутствует. Пользователь подтвердил закрытие. Вероятная причина прежнего сбоя — исправленная в Kobrowse потеря запрета Kobalt; причинность не доказана одним прогоном. Ручной сон — отдельный путь. [Доказательства и итог](doc/reports/beta11-automatic-standby-5e0008e.md). |
| Patch-only, версионный registry, перенос внешних материалов | **done / implementation and scoped CI verified**. Beta11 CI выше; beta10 [CI47335035873](https://github.com/Mutaracha/kobalt_ru/actions/runs/47335035873) SUCCESS на bce11cc0. Старое ожидание CI снято. Оригинальные uploads сохранены под external; ZIP53cd563 перенесён побайтово в external/reports/53cd563. |

Принятый цикл сносок/сна закрыт. **Новый отдельный дефект:** большая FB2 не открывается. Не требовать повторного
теста сна/сносок без нового воспроизведения. Кэш ранее закрыт пользователем как
не воспроизводящийся; полная Monotype Corsiva family отозвана, не pending.

## Новая задача: большая FB2 с изображениями

**B11-LARGE-FB2 — in progress / native component and scoped CI verified, reader integration pending.**
Host-прототип подтвердил501999 bytes структуры вместо203MiB XML и совпадение
всех188 ресурсов. Теперь в020 реализован C++/Qt BinaryIndex: bounded scan,
полная структура без binary interiors, ID/ranges/decoded hashes, отмена и
fingerprint guard;060 подключает native test с generated66MiB input.
[Реализация, ограничения и проверки](doc/reports/beta11-fb2-native-binary-index.md).
[CI47411763804](https://github.com/Mutaracha/kobalt_ru/actions/runs/47411763804),
source41a3ff57: все4 jobs PASS, включая native66MiB/original203MiB index и
Qt5 compile/package; локально19 beta11 +6 scripts tests/export8 PASS.
Компонент **ещё не подключён к reader** и не исправляет открытие книги сам по себе.
Подготовлен [непоставляемый integration draft](external/reports/large-fb2/reader-integration-draft.patch)
относительно runtime0b00cac1: worker-owned BinaryDocument, shared16MiB decoded cache,
seekable #id resolver до cover/layout и передача доступа в preview. Добавлены
нативные assertions page/cover pixel parity, seek и cancel. **Не собран и не запущен**;
канонические020/060 и последний проверенный CI остаются index-only.
Draft сохранён отдельно, чтобы ревью не превращало его в поставляемый runtime.
Следующее действие: закрыть generation/reopen/cache cases и fingerprint у direct
callers, перенести в ordered series, проверить экспорт и запустить native/Qt5 CI.
Следующий этап — source-generation lifetime, bounded resource reuse/seek и #id resolver
до cover/layout; затем fresh/rebind, старый cache, page/pixel parity и device/RSS.
Не увеличивать глобальные64/32MiB budgets и не менять prefix/three-turn/quiet.
[Host-эксперимент](doc/reports/beta11-fb2-binary-separation.md),
[отложенные направления](doc/reports/beta11-large-fb2-roadmap.md).

**done / repository policy:** upload-only external/docs не запускают Actions;
проверка по commit message заменена path allowlists, смешанный code/upload commit
остаётся проверяемым. Явный workflow_dispatch для проверки fixture сохраняется.
Правило закреплено в AGENTS; runtime/новая сборка этой правкой не меняются.

## Незакрытые проверки, не блокирующие принятый цикл

| ID | Статус | Следующее действие / граница |
|---|---|---|
| B11-HYBRID-DEVICE | **planned / targeted device checks not individually recorded** | В [аудите Hybrid](doc/reviews/beta11-fb2-hybrid-audit.md) остаются отдельные проверки: счётчик до/после adoption, TOC jump, поздний source search, ручные границы основного текста и сохранение позиции. Есть scoped CI и прежнее подтверждение TOC, но сегодняшняя приёмка сносок не означает прохождения всего checklist. Не расширять автоматически до полного corpus. |
| B11-UI-DETAILS | **deferred / no blanket device acceptance** | Полная проверка длин RU-строк, EN/RU имён стилей, отдельных About/font экранов не записана как выполненная. Только точечная проверка при необходимости; не возвращать старые уже принятые UI-задачи. |
| U11-FONT-CACHE | **deferred / documentation reconciliation** | Старый [upgrade checklist](doc/reports/patch-series/beta11-upgrade-checklist.md) требует сверки upstream88c417a и fork font identity. Beta11 уже перенесена, дефект кэша закрыт пользователем; сверить итог реализации/документа без автоматического нового исправления030. |

## Отложенные расширения и наблюдения

- **deferred / reassess after B11-LARGE-FB2 diagnosis:** saved-middle, секционная
  FB2-модель и prefix tuning; ленивые binary, bounded image decode/cache и lifetime
  крупных буферов — новые кандидаты, не начатая реализация.
  [Применимость и ограничения](doc/reports/beta11-large-fb2-roadmap.md).
- **deferred:** расширенная corpus/stress/multi-column матрица — по конкретному
  дефекту или новой структуре, а не все сочетания ради формального покрытия.
- **deferred / needs reproduction:** прежние EPUB-counter и freeze наблюдения.
  Нет нового воспроизводимого сценария; не выдавать за активные подтверждённые
  beta11-дефекты и не объявлять исправленными сегодняшним сообщением.
- Ввод номера страницы книги и R10 — не реализованные возможные расширения,
  не обещанный следующий этап.

## Правила продолжения

Three-turn/quiet gate, ручной сон, безопасное сохранение, EPUB upstream ownership
и пользовательские данные сохраняются. Новая работа — по выбранной оставшейся
проверке или новому дефекту, не по pending из архивного журнала.
При совместимом Bootstrap и неизменном payload основной пакет — малый
reader-library overlay; текущая приёмка не требует обновления/пересборки.

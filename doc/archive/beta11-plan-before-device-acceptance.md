# Исторический срез плана до приёмки source53cd563b

Superseded: это не активная очередь. Старые pending/blocked не восстанавливать.
Текущие статусы: [FB2_FORK_PLAN.md](../../FB2_FORK_PLAN.md).
Сохранён текст плана из bac08e6c без исправления исторических утверждений.

---

# Текущий аудит после a5fe3e5

Правило выдачи пакета обновлено в AGENTS.md: при совместимом Bootstrap и
неизменном необходимом payload основная ссылка — малый reader-library overlay.
Документирующая правка, новый runtime/CI не требуется.

**in progress / device validation pending:** device046b3aac выявил отдельную строку номера при title/p
и отсутствие отступа. Исправлены inline-host/run-in и repair старой cached формы;
разрешённое уменьшение текста FB2 по EPUB:0.64rem, индекс0.512rem с CSS-отступом.
Локальные19 Python tests/export8 PASS; CI47348113473 (runtime53cd563b,
сборка100079): новые native assertions и Qt5/package PASS.
Device-проверка новой дельты не выполнена.
EPUB/upstream cache versions/Bootstrap не меняются; выдавать малый пакет.
[Дельта и доказательства](doc/reports/beta11-device-046b3aac-review.md).

**in progress / automatic standby validation:** новый upload5e0008e/runtime53cd563b:
запрос19:41:13.679 попал в Full document и получил engine-busy/false;
цепочка сохранила отказ, kernel suspend внутри работы нет. После завершения
idle/true — ожидаемо. Наблюдаемый veto подтверждён на устройстве; старый overlap
и полный набор long-operation сценариев ещё не закрыты. Ручной сон проверять
отдельно; caller=Nickel/Kobrowse не устанавливает намерение пользователя.
Следующий шаг — раздельная маркировка automatic-only и manual-control опыта,
не новый hook по гипотезе. [Разбор](doc/reports/beta11-automatic-standby-5e0008e.md),
[методика](doc/validation/automatic-standby.md). Новая сборка не требуется.

Импортированная база857d9eb и исходный аудит:
[отчёт](doc/reports/beta11-post-a5fe3e5-audit.md).
Нижележащие pending/«текущий шаг» — исторический контекст, не активная очередь.

---

## Активная проверка устройства: задержка full count

**in progress / device acceptance blocked:** upload23e32eb, сборка bb15f057
(`external/reports/bb15f057`, каталог переименован). Та же копия «Бойни номер пять»,
подтверждено пользователем. Приняты4 turns;
Full document занимает45.5s реального времени, из них42.47s — системный suspend,
3.07s monotonic elapsed. Исправление пока не внесено. Нужно проверить race/обход
canSuspend при активном background build, сохранив three-turn gate и ручной сон.
[Подробная временная шкала и ограничения](doc/reports/beta11-device-background-23e32eb.md).
Добавлена регрессия `035-standby-count-regression` и подключены ранее не
запускавшиеся `platform.native-lifecycle`, `platform.standby-input`,
`model.engine-activity` в CI обоих профилей; результат ждёт прогона.
[Отчёт](doc/reports/beta11-standby-count-regression.md).
Диагностика сна (причина каждого решения, ответ Nickel и признак «гейт не
спрашивали») вложена в тот же слой `035`, отдельного патча у неё нет.
[Отчёт](doc/reports/beta11-suspend-decision-diagnostics.md).

## Версионные источники и внешние материалы

**in progress:** registry schema2 связывает beta10/beta11 с собственными upstream
SHA и series, CLI `--version`, раздельные выходы source-beta10/source-beta11.
Оба экспорта применены успешно; source-layout4 и beta11 tests14 PASS.
`test & diagnostic/` удаляется: FB2/archive — external/examples, diagnostics —
external/reports; старые catalog/status/WIP — reports/legacy-diagnostics.
Tracked uploads восстановлены из remote tree перед переносом, байты сохранены.
Ожидаются CI по новым путям и beta10 profile. Runtime patches не изменены.

# kobalt_ru — beta10 stable baseline / beta11 migration

Единственная активная очередь. История сборок не является очередью задач.
База: upstream `1796a32559dbb2912bd565990d1c7a0ca7ac4e52`, полная ordered серия
010/020/030/034/040/050/060 после консолидации; все патчи применяются вместе.
Последнее runtime-изменение: **e30a3075** — сужение вкладок настроек,
[CI45963000261](https://github.com/Mutaracha/kobalt_ru/actions/runs/45963000261) PASS,
пользователь подтвердил внешний вид. Обложка сна/выключения после закрытия ридера
также принята: runtime ac9cb0b8, отчёт070. Последний workflow-only commit
**40ec2610**, [CI45964437002](https://github.com/Mutaracha/kobalt_ru/actions/runs/45964437002)
PASS: временный cache probe/replay убран, checkout обновлён, три Node20 warnings устранены.
Вопрос кэша закрыт пользователем: проблема больше не повторяется.

## Внешний источник — текущая инфраструктурная задача

**done — реализация и CI:** переход на patch-only repository. База beta11 закреплена в
`upstream.lock.json`, новый вход `scripts/prepare_source.py`, инструкция
`doc/patch-only-build.md`. Корневые исходники/ресурсы/dependencies и старый
root-tree release workflow удалены; canonical7 patches, контрольные beta10 серии,
manual/fixtures и прежние CI-входы сохранены. Новая `external/` для пользовательских
примеров/отчётов/данных не является автоматическим overlay.
Локальный экспорт совпал с061a46c7 по всем файлам кроме source-info/provenance
(идентификатор сборки). Python beta11 tests14 PASS, source-layout tests3 PASS. Экспорт из нового дерева
воспроизвёл все1639 файлов кандидата, кроме метаданных source-info/provenance.
[CI46708329582](https://github.com/Mutaracha/kobalt_ru/actions/runs/46708329582),
commit53e2f0fb: все4 jobs PASS из чистого checkout без корневых исходников,
Linux5m34s, Qt5 3m53s; упаковка полного и малого ZIP успешна. Предыдущая
аппаратная приёмка и ограничения runtime ниже не меняются.

## Текущий шаг

**done — код и CI отдельного функционального аудита Hybrid FB2; device validation pending.**
Кандидат061a46c7, [CI46698908830](https://github.com/Mutaracha/kobalt_ru/actions/runs/46698908830)
**все4 jobs PASS**. Исправлены safe prefix cut при endnotes, lazy-anchor adoption,
whole-book words/time basis и ручные main-text boundaries без EPUB spine, native
chapter index/source search. Прежний strict pixel parity FAIL устранён, assertion
сохранён. Оба publication сценария0/3 turns, TOC9, native source/range tests,
3 EPUB parity scenarios и scoped regressions PASS. Следующее действие — устройство:
[отдельный аудит, пакеты и checklist](doc/reviews/beta11-fb2-hybrid-audit.md).
Аппаратная приёмка новых правок пока не заявляется; полного corpus/multi-column
combinatorial теста нет. Пользователь подтвердил предыдущее TOC исправление15964269.
**Три turns без изменения оформления и quiet gate оставить без изменений**,
как подтвердил пользователь. Нового benchmark ускорения не заявляем.

## Ранее завершённые этапы (не активная очередь)

**Этап4:** по screenshot согласованы русские подписи областей поиска: «Область
поиска: Вся книга» / «Текущая глава» и соответствующий выбор настройки.
CI46425564914 PASS (build d5a5afd7): RU UI captions для4 scopes и настоящий FB2
popup close → Show in book → Return через Canvas для4 комбинаций footnotes/nonlinear.
Проверка устройства новой сборки не заявлена; runtime FB2 не менялся. Статический
срез9 блоков fork integration описан в отчёте аудита. Далее — paired semantic
fixtures alignment/beautifier и дальнейшее upstream comparison.


**Актуальное продолжение beta11:** согласованная редакция перевода применена;
«читалка» заменена на «ридер» во всём runtime RU словаре, две подсказки сокращены.
Оставлен NV Sable с миграцией старого RU выбора KF Sable. CI46414101211 PASS
(build812a3aee): FB2 note roundtrip и EPUB↔FB2 publisher-font/page-map capability
проверки + locale/scoped regressions и Qt5 installer. Это не новая device acceptance.
[Перевод](doc/reviews/beta11-translation-review.md),
[аудит FB2/EPUB, этап3](doc/reviews/beta11-fb2-epub-audit.md).
Далее: note popup/Back UI, labels и hunk-by-hunk upstream comparison. Не удалять
общие опции только по расширению FB2. Статусы ниже — история первого кандидата.


**Новая активная задача: перенос на релиз beta11 в отдельном GitHub Actions
workflow.** Upstream9f74370f, сохранённый fork baseline65d656cb.
[План, ограничения и воспроизводимый аудит](platforms/beta11/README.md).
12 migration/collector unit tests PASS локально. Семь слоёв полностью перенесены,
27 исходных конфликтов разрешены,104 новых строки переведены. Upstream OTA
отключена guard-ом без отключения recovery/profile migration и KOSync.
Qt5 compile/tests + installer validation прошли в CI46306647474; Linux gate
потребовал обновления полноты regression списка настроек до41 (fork comics +
beta11 normalize_light_weights). Повторный полный CI46307423661 PASS: Linux/Qt5 compile+tests, audit, OTA safety
и installer validation. [Пакет](https://github.com/Mutaracha/kobalt_ru/actions/runs/46307423661/artifacts/15329035857)
для проверки устройства, не hardware-verified release.
[Отчёт074](doc/reports/patch-series/074-beta11-full-port.md).
Beta10 series/workflow сохраняются без изменения. Временную cache-probe матрицу
не возвращать. Пользователь установил пакет и подтвердил: основные функции
работают, позиция в книге сохранена. Базовая проверка устройства пройдена;
прохождение каждого пункта расширенного checklist отдельно не заявлено.


Текущий цикл исправлений закрыт. Уборка исторической диагностики и актуализация
документации — без изменения runtime. Действующий итог:
[072: cleanup и аудит навигации](doc/reports/patch-series/072-cleanup-and-navigation-audit.md).
Исторические статусы ниже читаются вместе с позднейшими отчётами069–072;
отложенные задачи не превращаются в текущие блокеры.
Проверено по полному стеку: ввод номера страницы **книги** не реализован;
диалог `SearchPanel::choosePage` выбирает страницу результатов поиска.
Это возможная новая функция, не часть уже принятого исправления.


**Targeted FB2 fixes — done, CI PASS, device accepted.** Runtime 1894d058.
Пользователь подтвердил Hybrid на новой книге и предпросмотр после comics on/off.
Оба исправления находятся в основном 030; regressions — в 030/034/040,
регистрация — в 060. Восьмого патча/отдельной накладки нет.
[Исправления, red/green evidence и приёмка](doc/reports/patch-series/069-fb2-preview-and-zero-fraction-fixes.md).
Saved-position/cache/size guards Hybrid сохранены. Дополнительные логи и новая
установка не нужны; это обновление статусов не меняет принятый runtime.

**Ограниченный цикл рефакторинга завершён.** R01–R09 выполнены;
R10 lifecycle оценён и оставлен без runtime-изменений: польза дополнительного
объединения не оправдывает риск отмены задач/сохранения/USB/Hybrid.
[Оценка R10 и итоговая ревизия](doc/reports/patch-series/067-lifecycle-review-and-refactor-closeout.md).
Этот завершённый рефакторинг не включал последующие targeted fixes выше;
последняя принятая сборка с ними — `1894d058`.

**R09 — done, CI PASS, device accepted.** Подготовка текста StatsCell отделена
от геометрии; frozen-algorithm и real-widget regressions PASS.
[Область и проверки](doc/reports/patch-series/066-reading-data-presentation-refactor.md).

**R08 — done, CI PASS, device accepted по всему списку.**

Порядок всех семи патчей и их SHA256 повторно проверен. 15 локальных tests PASS;
1552 runtime files соответствуют reference. Кэш/Hybrid algorithms и beta11
font-cache integration не менялись. R10 не реализован и не объявляется проверенным
на устройстве: возврат только с отдельной пользой/дефектом и scope.

**R07 — done, CI PASS, device accepted.** Пользователь подтвердил c0ebc0fe.
[Область](doc/reports/patch-series/064-feature-normalization-refactor.md).

**R06 — done, CI PASS, device accepted.** Пользователь проверил b390fefa и разрешил
продолжать. [Область](doc/reports/patch-series/063-font-coverage-refactor.md).

**Проверка устройства R04/R05:** пользователь сообщил «проверил изменение шрифтов
и сноску в статусбаре. можно переходить дальше». Фиксируем положительный результат
этого scope, не приписывая ему полную проверку EN/RU/пользовательских имён стилей.

**R05 — статус меню: implemented, CI PASS, device checked (reported scope).** Сериализация эффективного
режима и чистая операция toggle перенесены в существующий menustatus модуль.
UI writer/callback и глобальный выбор сохраняются. 15 локальных Python tests PASS,
новые native cases выполнены CI45815527684 (все 3 jobs PASS). Следующий шаг: [чек-лист R05](doc/reports/patch-series/062-menu-status-refactor.md).
R04 пока остаётся device pending; продолжение работы не трактуется как его приёмка.

**U11-FONT-CACHE — deferred до обновления upstream.** При выборе базы beta11
проверить включение 88c417a и согласовать upstream content-addressed font identity
с нашим SetFontFileIdentity, не накладывая два исправления вслепую. Текущий 030
не менять. [Порядок интеграции и проверки](doc/reports/patch-series/beta11-upgrade-checklist.md).

**R04 — имена встроенных стилей: implemented, CI PASS, device pending.** Потребитель
больше не обращается к strings::detail: точное EN/RU распознавание инкапсулировано
в строковом слое. Поведение и запись preset не меняются. Добавлены независимые
native cases, 15 локальных Python tests PASS; CI45812629293 все 3 jobs PASS.
Следующий шаг: [чек-лист R04](doc/reports/patch-series/061-preset-name-refactor.md).

**R03 — done, CI PASS, device accepted.** Пользователь проверил 2ffacc74 и разрешил
продолжать. [Область](doc/reports/patch-series/060-letter-text-refactor.md).

**R02 — done, CI PASS, device accepted.** Пользователь проверил 9bd9c6b4 и разрешил
продолжать. [Область](doc/reports/patch-series/059-font-role-refactor.md).

**R01 — done, CI PASS, device accepted.** Пользователь проверил ef732b78 и разрешил
продолжать. [Область приёмки](doc/reports/patch-series/058-toolbar-code-refactor.md).

**Полная сверка переводов — done (реализация), CI PASS, device pending.** Пользователь
принял аудит с исключениями: описание light gesture не менять, «Каждую страницу»,
описание ленточки с процентом и «По файлу» без пометы default. Применены 18 значений
в 010; 1837 ключей/placeholders проверены, 15 локальных regressions PASS. Меняется
только RU-каталог. Включено в успешный CI45803184134. Следующий шаг: проверка длины
на устройстве. [Итог](doc/reports/translation-beta10/full-catalog-accepted.md).

**Перевод — реализовано, CI PASS, device pending.** Приняты предложения beta9→beta10,
«Письмо» и поправки publisher pages / international fonts / kosync. Восстановлены
пропущенные сведения о режимах анимации. Изменён только RU-каталог в010;
15 локальных series/package/equivalence тестов PASS,1837 EN/RU ключей и placeholders
проверены. Включено в успешный CI45803184134; длина текста на устройстве ещё не проверена.
[Состав и точные значения](doc/reports/translation-beta10/accepted.md).

Пользователь принял последние интерфейсные доработки **5b45f2c7**: компактные вкладки,
выбор языка и формулировку времени в Letter. Ранее приняты close caption/wordmark и
работа menu-status с первой минуты. Непроверенные отдельно экраны не принимаются
автоматически. Длительное наблюдение кэша продолжается; несколько Accurate рестартов
и reboot пока без повторения задержки.

Согласованный технический этап — **консолидация системы патчей без переработки кода**.
[056: соответствие и доказательство](doc/reports/patch-series/056-patch-consolidation.md).
29 исторических слоёв сведены к7 функциональным; локально1551 файлов runtime полностью
совпадают с полной старой серией5b45f2c7. Проверка равенства включена в CI;
**CI45693243999 все jobs PASS**: полная серия/equivalence, selected native/lifecycle,
archived FB2 replay, Qt5/package. Runtime-файлы совпадают с эталоном5b45f2c7; новый
commit/provenance не объявляется идентичным ELF/ZIP. Этап консолидации завершён.
Длительную проверку кэша можно продолжать на уже установленном5b45f2c7 без обновления.

## Очередь — порядок закрытия

Оценка FB2-задач и критерии остановки: [выигрыш/сложность](doc/reports/patch-series/fb2-hybrid-cost-benefit.md).
Не оптимизировать ради долей секунды с усложнением восстановления/якорей; корректность
не приносится в жертву скорости. Неизмеренный выигрыш не считать доказанным.

| Порядок / ID | Статус | Следующее действие / критерий закрытия |
|---|---|---|
| 1 / B10-UI | partial device accepted | Exit-wordmark, close caption, OFF persistence и cleanup wording приняты. About wordmark исправлен через shared Instrument Serif role; CI PASS/device visual pending. |
| 2 / B10-CACHE | done: observed save/read lifecycle | 46ecb8f: все 12 saves=true; измеренные H1/H2/A1/A2 имеют disk hits, retained отдельно. Низкая стабильная задержка A1 не заявлена: это B10-CACHED-LAYOUT. |
| 3 / B10-CACHED-LAYOUT | short device check positive; extended check pending | Recurrent font_list mismatch in050; temporary system-copy path instability reproduced in051 and corrected in052. Several opens including after reboot without reproduced delay per user; continue longer in combined build, no new log reasons0 claim. |
| 4 / B10-HYBRID-COVERAGE | done: bounded host tests PASS | 044–046 prefix/full anchors/count/notes/images, park/cancel/close and resource-backed session/lease gates. CI45636420364 PASS; no claim of full device matrix. |
| 5 / B10-FONTS | CI PASS, device visual pending | 055/056 Noto subset85%; 057 RU Shantell Sans Italic instead of Caveat. English Kalam/classic/Instrument brand unchanged. Report047 cmap audit and sample organization complete. 059/049 supersedes058: NV Literata/KF Sable/NV Publica, cmap picker filter, standalone Literata/Lora removed; CI PASS. |
| 6 / B10-MENU-STATUS | implemented: CI PASS, initial device behavior accepted | Общий для всех книг toggle существующей строки состояния: часы + батарея остаются, время текущего сеанса ↔ страница в книге по нажатию. Persistent global preference, формат/estimated/pending как у BookPage колонтитула. Подробный контракт ниже. |

## B10-MENU-STATUS — согласованный контракт

- Нажатие на существующую строку «Часы, батарея и время текущего сеанса» меняет
  только альтернативное содержимое времени сеанса: **страница в книге**.
  Следующее нажатие возвращает время текущего сеанса; часы/батарея не исчезают.
- Режим — общая настройка приложения, не per-book. Сохраняется между книгами
  и перезапусками; исходный режим при отсутствии настройки — время сеанса.
- Использовать ту же семантику и formatter BookPage, что у колонтитула:
  whole-book page/pages, estimated/calculating и применимые publisher/screen labels.
  Не показывать local prefix total как полный; не запускать layout ради строки.
- Не менять настройку/содержимое самих колонтитулов и не возвращать отдельную
  удалённую полосу под toolbar. Чтение сеанса и Stats продолжается в обоих режимах.
- Переключение должно быть доступно и в начале сеанса: нынешнее скрытие подписи
  до пяти минут не должно делать tap target недоступным. Сохранить общую политику
  показа/скрытия строки и штатных панелей, не добавлять постоянно видимую полосу.
- Проверки: два нажатия, первая минута, смена книги/restart, full и partial/pending,
  обновление после page turn/full-ready, RU/EN и день/ночь, длинные значения/hit area;
  отсутствие лишнего reflow и сброса длительности сеанса. Визуальная приёмка отдельно.

## Отложено — не блокирует закрытие текущей реализации

| ID / область | Причина / условие возврата |
|---|---|
| Дополнительный tuning prefix / saved-middle / секционный FB2 engine | Измеренной дополнительной пользы нет; риск anchors/dependencies/adoption высок. Только отдельный сценарий с доказанным заметным выигрышем и новым согласованием. |
| Расширенная corpus/stress matrix | Выполняется только ограниченный correctness gate выше; расширять по конкретным дефектам/новым структурам, не по всем сочетаниям. |
| B10-EPUB-RECHECK | Проверка прежнего counter-наблюдения без собственного изменения EPUB алгоритмов. Beta9 evidence не доказывает beta10-дефект. |
| B10-FREEZE | blocked: нужны воспроизводимый beta10-сценарий, время/source и логи. Не объявлен исправленным, speculative legacy fixes не переносить. |

## Выполнено в текущей серии

- Полный стек beta10: FB2, comics, RU/CLDR/согласованные строки и presentation,
  toolbar/swipe, сборка/provenance. df8e910a: запуск и raw FB2 подтверждены пользователем.
- 034: начальная частичная вёрстка новой FB2, фоновый полный документ,
  сохранение native anchors и безопасный full fallback. Это стартовый префикс,
  не произвольная секционная модель FB2. Saved-position/cache открытия полные.
- 7f47164: исправлены автоматический swap при отключённом кэше и метаданные
  первых кадров. Пользователь подтвердил ускорение первой книги и правильный
  счётчик во время расчёта; логи показывают успешные saves и disk reuse.
- eafb6161: Instrument Serif у exit-wordmark и switchable diagnostics; CI PASS,
  устройство ещё не проверено. Подробности: [текущее evidence](doc/reports/patch-series/034-hybrid-summary-and-7f47164.md).

## Границы дальнейшей работы

Ускорение открытия с сохранённой середины и полноценная секционная FB2-модель
не реализованы и не являются автоматически запланированным этапом: это отдельное
расширение, требующее согласования. EPUB алгоритмы остаются upstream-owned.

Решения: [действующие](doc/fork-decisions.md). Проверки: [beta10](doc/validation/beta10-device.md).
Журнал: [beta10](doc/reports/patch-series/README.md). Данные: [каталог](test%20%26%20diagnostic/README.md).
История: [архив](doc/archive/README.md). Старые pending-статусы оттуда не восстанавливать.

### Superseding font decision

Задача полной Monotype Corsiva family **отозвана** последним решением пользователя.
В final active series055 Noto Regular+Italic уже интегрированы (CI PASS), device visual
pending; не добавлять остальные шесть faces, не возобновлять full-Monotype task.
Standalone RU-only overlay остаётся историческим comparison baseline с прежним шрифтом;
обновлённый устанавливаемый пакет — полная ordered series с055.

### Beta11: этап 5 парного FB2/EPUB аудита завершён

Пользователь подтвердил перевод поиска. Парные semantic fixtures и существующие
alignment/beautifier suites прошли Linux CI; Qt5 build и остальные jobs также PASS:
[46433937676](https://github.com/Mutaracha/kobalt_ru/actions/runs/46433937676),
commit `f8ee6b46`. Production helpers на этом этапе не менялись и не удалялись:
различия semantic alignment между FB2 elements и EPUB classes подтверждены как
текущая policy. Это не hardware acceptance и не полный upstream differential test.
Методика, ограничения и оба пакета: [аудит](doc/reviews/beta11-fb2-epub-audit.md#этап-5-парные-semantic-fixtures-для-alignment--beautifier).

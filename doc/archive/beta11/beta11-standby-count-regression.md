# Регрессия: standby во время фонового подсчёта

Источник проблемы: `external/reports/bb15f057/diagnostics.zip` (upload23e32eb).
Сессия последней «Бойни номер пять»: четыре принятых перелистывания, затем
`Full document` 20:22:16.550 → `full-document-ready` 20:23:01.310. Boot-время
45.5 s, monotonic 3.07 s, из них 42.47 s — успешный системный suspend
(`/sys/power/state`, попытка23). То есть ожидание — это сон посреди расчёта.

## Что проверено кодом

- `NativeLifecycle::canSuspend()` обязан возвращать false, пока
  `engineActivity().quiescent()` ложно, то есть пока идёт `EngineJob`.
- `EngineJob` стоит вокруг `refinePageEstimate`, а `prepareFullDocument()`
  вызывается изнутри этого же job. Значит активный подсчёт обязан блокировать
  standby.
- Reader — один модуль `kobalt.so`; PID в журнале один (212), поэтому версия
  «разные копии счётчика в разных библиотеках» отпадает.

Почему сон всё же произошёл, по логу доказать нельзя: он не содержит решений
`canSuspend` вместе с состоянием активности. Возможные причины — гонка между
разрешением и стартом работы либо обход проверки со стороны Nickel. Runtime не
менялся: нет доказанной причины, а согласованный three-turn gate трогать нельзя.

## Найденный пробел проверки

До этого изменения `kobalt-native-lifecycle-tests`, `kobalt-engine-activity-tests`
и `kobalt-standby-input-tests` **не собирались и не запускались** ни в
`beta11.yml`, ни в `patch-series.yml`. Тест `platform.native-lifecycle`
проверял только `EngineDrain` вокруг сохранения, но не активный `EngineJob`.
Поэтому ситуация «уснули посреди подсчёта» не могла быть поймана CI.

## Что добавлено

- `platforms/beta11/patches/035-standby-count-regression.patch`: в
  `tests/model/native_lifecycle.cpp` добавлен случай — при активном `EngineJob`
  suspend запрещён, запрещён после `standby-request`, запрещён после
  `checkpoint()`, и снова разрешён после завершения job.
- `prepare_candidate.py`: требование «ровно 7 патчей» заменено на «не менее 7
  исходных слоёв, ничего не остаётся в planned», чтобы узкие regression-патчи
  могли идти после слоёв.
- Оба workflow собирают и запускают эти три набора:
  `platform.(native-lifecycle|standby-input)`, `model.engine-activity`.

Устройством не подтверждено; Qt в этой среде нет, поэтому результат даёт только CI.

## Результат прогона a5fe3e57

- beta11 audit/safety `46746053391`: updater-safety, audit, Full beta11 fork
  (linux) и (qt5) — success; linux-задача собрала и запустила новые наборы.
- patch-series `46746053373`: check-ready-prefix, compile-prepared-prefix
  (linux) и (qt5) — success.
- Локально до пуша: `unittest` 4+14+13 PASS, эквивалентность рантайма
  1552 файла, полный экспорт beta11 с новым патчем, `--verify-ready` PASS.
- Скачать пофайловые логи job'а не удалось (EOF на подписанных Azure-ссылках),
  поэтому «сборка и запуск новых наборов» подтверждены успехом job'ов, но не
  построчным выводом ctest. Runtime-поведение не менялось: патч трогает только
  тест.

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

Тест пока не подтверждён устройством и не запускался в CI: Qt в этой среде нет.
Первый прогон — следующий push-запуск beta11.

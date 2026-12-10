# Диагностика решений о сне — текущие границы

Реализация находится в слое035. Она не устраняет сон во время Hybrid count.
Существующие active EngineJob/standby/checkpoint regressions не воспроизводят
полную реальную последовательность Nickel → hook → kernel suspend.

`can-suspend` содержит reason/allowed и состояние engine, прочитанное ПОСЛЕ
проверки quiescent. Это не атомарный снимок причины принятого решения.

`can-suspend-answer` теперь содержит:
- previous: ответ следующей функции в цепочке (не обязательно Nickel);
- allowed: итоговый ответ; kobalt_checked: был ли вызван наш gate;
- caller_module/caller_symbol: адрес возврата непосредственного вызывающего;
- chain_module/chain_symbol: владелец следующей функции через dladdr.

Восстановлено исходное short-circuit: при previous=false наш canSuspend не
вызывается, поскольку beforeStandby — callback, а не чистое наблюдение.
Attribution выполняется только при включённой диагностике; dladdr может вернуть
unknown, а символ может отсутствовать в stripped бинарнике. Это не изменение
владельцев GOT и не механизм сцепления чужих перехватчиков.

В kernel-suspend-result прежнее неоднозначное gate_asked переименовано в
`gate_answer_during_power_write`; добавлено gate_answers_before_write, сохранено
общее gate_answers. Нулевое изменение означает только отсутствие ответа МЕЖДУ
входом и выходом power-write hook, но НЕ отсутствие более раннего вопроса.
По одному false нельзя делать вывод, что Nickel обошёл Kobalt.

Источник идеи caller/chain: Mutaracha/Kobrowse, ревизия019df2c2, ветка
arena/526c6b4a-kobrowse. В доступных двух ZIP нет новых caller-aware строк;
они не устанавливают причину дефекта Kobalt. Происхождение и байты архивов:
[external](../../external/reports/kobrowse-sleep/README.md).

Далее: сопоставить реальный порядок can-suspend-answer, начала EngineJob,
standby и kernel-suspend-result; различить вызов из Kobrowse/другого плагина,
окно между проверкой и стартом работы и реальный обход. Не менять three-turn/
quiet gate и ручной сон на основании одной гипотезы.


Проверка runtime046b3aac: CI47337766672 SUCCESS, Qt5 compile/link/package и
выбранные Linux native lifecycle/engine-activity/standby-input PASS.
Caller/chain поля на настоящем устройстве пока не проверены; новых аппаратных
логов этого runtime нет. Сборка100073 позволяет собрать их, но не объявляется
исправлением сна.

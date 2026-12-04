# Источник данных Kobrowse

По разрешению пользователя исследована ветка Mutaracha/Kobrowse
`arena/526c6b4a-kobrowse`, ревизия `019df2c2785e85cf2f85e692eaf7d4ae40088f78`.
В main этой реализации нет. Изучены doc/sleep-lifecycle.md,
src/kobrowse.cc (callerModule, kobrowse_can_suspend, описание GOT-слотов)
и src/standby_guard.cc. Код hooks/цепочки Kobrowse в Kobalt не переносится.

ZIP получены побайтово через GitHub Contents API из logs/ на этой ревизии:
09c2fee.zip и f91fd0e.zip. В каждом находится kobrowse.log. В доступных
архивах нет новых строк `standby: canSuspend ... from=...` или карты slots;
09c2fee содержит более ранние sleep hide/restore. Они не доказывают источник
вызова или обход Kobalt. Новейший caller-aware sleep.log в этом дереве не найден.

Идея caller/chain attribution использована для событий диагностики Kobalt;
перестановки hooks, новые GOT-перехваты, wake locks и управление чужими окнами
не добавлялись. Это не исправление сна и не подтверждение поведения устройства.

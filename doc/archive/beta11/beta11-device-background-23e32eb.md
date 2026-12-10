# beta11: длительное ожидание full count на устройстве

Источник: `external/reports/bb15f057/diagnostics.zip` (каталог переименован из ошибочного
`061a46c`), upload23e32eb. Startup указывает **bb15f057**, source_modified=false,
v1.0-beta.11, Qt5.2.1, firmware4.38.23852 — имя каталога теперь совпадает со сборкой.
Пользователь подтвердил: книга — та же самая копия без изменений. Сам файл в архив
не вложен, но идентичность книги задана пользователем, а не выведена из лога.
Последнее открытие: «Воннегут Курт - Бойня номер пять.fb2»; rendering_mode=hybrid,
inpage_footnotes=true, hide_nonlinear_fragments=false, disable_reader_standby=false.

## Подтверждённая последовательность последнего открытия

Использованы events.jsonl и boot/monotonic timestamps; state.json — только snapshot.

| UTC из журнала | Событие |
|---|---|
| 20:22:04.854 | Reading, initial open4320ms; native FB2 prefix,43 laid-out/39 visible pages |
| 20:22:05.943 | Первый принятый turn завершён, page1 |
| 20:22:07.402 | Второй turn, page2 |
| 20:22:07.486–07.802 | Первый участок Full document,316ms; это ещё не full-document-ready |
| 20:22:12.096 | Третий turn, page3 |
| 20:22:14.176 | Четвёртый turn, page4 |
| 20:22:16.550 | Начало очередного Full document участка |
| 20:22:18.236 | standby-request, attempt23 |
| 20:22:18.253–20:23:01.133 | Запись /sys/power/state успешно выполнила suspend |
| 20:23:01.310 | full-document-ready,333 pages,from_cache=false,parks=0 |
| 20:23:01.441 | Full document завершён; elapsed_ms3067.734 |

Весь участок Full document: boot delta45535ms, monotonic delta3068ms.
Разница **42467ms — время suspend**, а не доказанное время работы pagination.
Для самой записи /sys/power/state: boot delta42880ms, monotonic414ms,
разница42466ms. Два независимых интервала согласуются.
После возврата записи power/state до full-document-ready прошло820ms по boot clock.
Monotonic elapsed не является CPU time: это время без системного suspend, включая
обычное ожидание. Утверждение «CPU считал45 секунд» этим логом опровергается.

## Вывод и границы

Четыре page turns приняты. Основная длинная пауза подтверждённо совпадает с
успешным standby во время незавершённого Full document. Это отдельная проблема
энергетического lifecycle, не основание менять согласованный three-turn gate.
Ранний Full document участок после второго turn тоже требует отдельной проверки
пути подготовки; по одному названию события нельзя заключить, что third-turn
scheduler был исполнен неверно или что316ms означают полную готовность.

Статический просмотр показывает EngineJob вокруг refinePageEstimate, проверку
engineActivity().quiescent() в NativeLifecycle::canSuspend и hook штатного
canSuspend. Однако в момент реального suspend незавершённый full build не
предотвратил standby. Лог не содержит решений canSuspend с состоянием активности:
нельзя доказать, был ли это race после раннего разрешения, обход проверки Nickel
или иная рассинхронизация учёта. Runtime исправление пока НЕ сделано.

Следующее: проверить цепочку canSuspend → suspendDevice → power/state на гонку,
добавить regression для старта фоновой работы после предварительного разрешения.
Не подменять это kernel wake lock или постоянным disable_reader_standby; ручной
сон, USB и выключение должны сохранять прежний безопасный lifecycle.
Аппаратная приёмка пункта background calculation пока **не пройдена**.

## Повтор на новой копии книги (upload c850aaa)

Источник: `external/reports/bb15f057/diagnostics 1.zip`, uploadc850aaa. Тот же
бинарник `bb15f057`, source_modified=false, прошивка4.38.23852, Qt5.2.1.
Книга в журнале — `Бойня номер пять2.fb2` (другое имя файла, чем в прошлом
прогоне), поэтому совпадение с прежней копией логом не подтверждается: это
отдельный файл на устройстве. Настройки те же: hybrid, NV Literata54px450,
line120, inpage_footnotes=true, hide_nonlinear=false,
disable_reader_standby=false.

### Ситуация воспроизвелась

- Фоновый `Full document` начат21:21:35.013, `full-document-ready` —21:22:02.033:
  333 страницы, `from_cache=false`, `parks=0`.
- Wall от старта до готовности **27.664s**, monotonic — **2.948s**,
  `elapsed_ms` job'а3068.9.
- Пересечение: единственный долгий suspend (попытка7, запись
  `/sys/power/state`21:21:36.002–21:22:01.133) длился **25.13s** и целиком
  накрыл job'ы `Page estimates`(15) и `Full document`(16).
- Все остальные шесть suspend в этом журнале (2.06–7.04s) не пересекались ни с
  одним job'ом. Суммарно в журнале52.0s сна.

### Сравнение с прошлым прогоном (тот же бинарник)

| | прошлый (23e32eb) | новый (c850aaa) |
|---|---|---|
| wall старт→готово | 45.4s | 27.7s |
| в т.ч. suspend | 42.47s | 25.13s |
| monotonic работы | 3.07s | 2.95s |
| полный расчёт | 333 стр., не из кэша | 333 стр., не из кэша |

Одинаковый итог333 страницы и одинаковое monotonic-время подтверждают, что это
тот же расчёт; «небыстрый» — целиком эффект сна, а не рост объёма работы.
Между прогонами объём вычисления не изменился ни на проценты.

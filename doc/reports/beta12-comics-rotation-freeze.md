# Зависание комикса при повороте portrait→landscape (сборка `d41ccff`)

Книга `Sin City vol 5.kepub.epub`, около 15 перелистываний в портретной
ориентации, затем поворот в альбомную: экран остаётся на служебной странице,
обратный поворот в портретную не помогает, меню не открывается, помогает только
перезагрузка устройства. Источник — `external/reports/d41ccff/diagnostics_2.zip`
(сессия `d41ccff`, `events.jsonl`).

## Хронология по журналу

Метки времени — `monotonic_ms` из `events.jsonl`, округлены до десятых секунды.

| Время, с | Событие | Значение |
| --- | --- | --- |
| 150.53 | `engine-work-start Full document` | фоновая достройка книги перед поворотом |
| 150.83 | `reader-resize-text` 1680×1264, `whole-book-redraw-wait` | поворот в альбомную ориентацию принят |
| 150.84 | `engine-work-end Full document`, `render-start` | кадр новой ориентации собран |
| 151.53 | `comic-page-paint` page 7, `mode=spread`, `elapsed_ms=634.8` | страница нарисована за 635 мс |
| 151.56 | `render-end` page 7, `frame-ready` page 7 | кадр альбомной ориентации готов |
| 151.60 | `rotation-blank-submitted` | Qt отправил пустой кадр **после** готового кадра |
| 152.32 | `comic-page-paint` page 6, `visible=false`, 730.8 мс | предотрисовка соседней страницы |
| 153.14 | `comic-page-paint` page 0, `visible=true`, 636.3 мс | нарисована первая страница вместо текущей позиции |
| 153.18 | `engine-work-end Page estimates` | фон закончил всю работу |
| 156.04 | `standby-request`, `can-suspend reason=idle`, `kernel-suspend` | уход в спящий режим по бездействию |
| 156.75 | `reader-resize-text` 1264×1680, `whole-book-redraw-wait` | поворот в портретную ориентацию **во время спящего режима** |
| 156.82 | `render-end` page 15 (62 мс), `frame-ready` page 15 | кадр портретной ориентации готов |
| 156.87 | `rotation-blank-submitted` | и снова пустой кадр **после** готового кадра |
| 157.22 | `standby-resumed` | устройство вернулось из спящего режима |
| 157.44 | `engine-work-end Page estimates` | фон пуст, работы нет |
| 159.97–165.34 | `input-event` (8 нажатий) | нажатия доходят до приложения |
| 161.00 | `can-suspend reason=recent-touch` | приложение видит касания |
| — | ни одного `reader-refresh-phase`, `render-*`, `page-turn-*`, `panel-open` | ни перерисовки, ни реакции интерфейса |
| 164.03, 168.03 | `kernel-suspend` | повторный уход в спящий режим |
| 168.43 | последняя запись процесса 215 | процесс больше не проснулся |
| 403.02 | первый `display-flush` процесса 218 | новое приложение после перезагрузки |

Итог по журналу: приложение осталось живо (нажатия читаются и логируются), но
после 157.44 не запросило ни одной перерисовки; экран сохранил последний
присланный кадр — пустой кадр поворота. Процесс вошёл в спящий режим в 168 с и
не вернулся из него до перезагрузки.

## Что этому соответствует в коде

Все ссылки — на собранное дерево `build/source-beta12/` (серия 010→090).

1. **Пустой кадр поворота приходит после готового кадра.** Его отправляет Qt
   внутри поворота (`src/hosts/kobo/display/page_animation.cpp:238-256`,
   событие `rotation-blank-submitted`). Отменить его приложение не может —
   значит после него обязан прийти ещё один кадр с содержимым. В 151.60 и в
   156.87 такого кадра не было.
2. **Перерисовка после пробуждения запрашивается один раз.**
   `Reader::wakeReader()` (`src/app/reader/window/reader.cpp:383-420`)
   заканчивается `refresh()`, а `Reader::refresh()`
   (`src/app/reader/window/reader_refresh.cpp:74-88`) выходит без единой фазы,
   если `lifecycleHidden` или `rebuildingOverlay`, и выходит **до** фаз в ветке
   `if (!rotationTarget.isEmpty())`: там он вызывает `presentRotation()` только
   при свободной сессии и свободном предпросмотре. Повторного запроса
   перерисовки в этой ветке нет.
3. **`presentRotation()` способен навсегда оставить поворот
   незавершённым.** `src/app/reader/window/reader.cpp:1215-1237`: сначала
   `rotationTimer.stop()`, затем `if (!pendingRotation || lifecycleHidden ||
   closing) return;`. При скрытом окне (спящий режим) таймер уже остановлен, а
   `pendingRotation` и `rotationTarget` остаются заполненными — и больше никто
   их не обработает.
4. **Заглушка страницы сама отбрасывает ввод.** `ReadingPage::event()`
   (`src/app/reader/views/reading_page.cpp:1231-1246`) при
   `changingViewport == true` помечает принятыми и не пропускает дальше
   `TouchBegin/Update/End/Cancel` и все события мыши. Флаг ставится в
   `refresh()` (`reader_refresh.cpp:189`) при `session->wholeBookRedrawPending()`
   и снимается только следующим `refresh()` (`reader_refresh.cpp:190-193`),
   когда сборка закончилась и сессия свободна. Если такого `refresh()` больше не
   было, страница навсегда остаётся заглушкой и глохнет для касаний — это и есть
   наблюдаемое «меню не реагирует» при живом приложении. Отдельно, пока
   `rotationTarget` не пуст, ввод отбрасывается ещё и в
   `src/app/reader/window/reader.cpp:840-847`; в этом журнале признаков того,
   что дело было именно в нём, нет (поворот приходил изменением геометрии, а не
   через `prepareRotation`).
5. **Однократный таймер перерисовки не перезапускается.**
   `src/app/reader/window/reader_build.cpp:2279-2285`: `resizeTimer`
   однократный, и его обработчик отказывается работать при
   `lifecycleHidden`/`services.lifecycle.suspended()`. Если он сработал во время
   спящего режима, повторной попытки не будет.

Причина (совпадает со всеми записями журнала): поворот второй раз пришёл в
момент, когда читатель уже был скрыт спящим режимом. Кадр новой ориентации
успел уйти на экран, но сразу за ним пришёл пустой кадр поворота от Qt, а
следующего `refresh()` не было: `wakeReader()` заканчивается одним `refresh()`,
который в ветке поворота или при скрытом окне выходит без перерисовки. Поэтому
флаг заглушки страницы (`changingViewport`, пункт 4) не снялся, экран остался
пустым, а ввод отбрасывался самой страницей. Второй, независимый вклад даёт
пункт 2: `presentRotation()` останавливает таймер и при скрытом окне выходит,
оставляя поворот незавершённым без единого повторного запроса.

## Сделано в этой сборке

**Патч 091 (`091-rotation-freeze-telemetry`), только диагностика.** Новые
события, чтобы следующая сессия назвала виновную ступень по имени:

| Событие | Где | Поля |
| --- | --- | --- |
| `rotation-strand` | `Reader::presentRotation()` перед каждым ранним выходом | `reason` (`no-pending`/`hidden`/`closing`), `target_empty`, `timer_active`, `hidden`, `closing` |
| `reader-refresh-skip` | оба ранних выхода `Reader::refresh()` | `reason` (`hidden`/`rotation`), `lifecycle_hidden`, `rebuilding_overlay`, `rotation_pending`, `main_busy`, `preview_busy`, `viewport_transition`, `rotation_timer` |
| `reader-viewport-transition` | постановка и снятие заглушки страницы | `reason` (`whole-book-redraw`/`settled`/`resize`), `main_busy`, `prepared` |
| `reader-input-drop` | отбрасывание ввода заглушкой (первое событие, далее не чаще раза в секунду) | `type`, `transition_ms`, `image_empty`; при снятии ограничения — `released=true` |
| `wake-refresh` | конец `Reader::wakeReader()` | `viewport_transition`, `rotation_pending`, `rotation_timer`, `main_busy`, `resize_pending`, `menu_visible` |

**Патч 092 (`092-rotation-freeze-fix`), поведение.** Состояние больше не может
остаться без перерисовки:

- `presentRotation()` при скрытом окне не теряет поворот: таймер повтора
  остаётся взведённым, и пробуждение его предъявляет.
- `refresh()` в ветке поворота взводит `rotationTimer`, если тот не запущен, —
  поворот всегда имеет повторный запрос.
- `wakeReader()` и `resizeEvent()` запускают ограниченную цепочку
  `requestSettledFrame()`/`settleFrame()` (до 20 попыток по 250 мс): она
  вызывает `refresh()` до тех пор, пока не снят поворот и не снята заглушка
  страницы, и прекращается сама.
- `ReadingPage::event()` перестаёт глотать ввод, если заглушка живёт дольше
  3 с: читатель остаётся управляемым даже при потерянном кадре, а
  `reader-input-drop` с `released=true` фиксирует этот случай в журнале.

## Прогон на устройстве `acf4753`: что показал журнал

Источник — `external/reports/acf4753/diagnostics.zip` (процесс 215, тот же
сценарий: около 15 перелистываний и повороты, один поворот пришёлся на уход в
спящий режим в 217,03–217,98 с).

| Поворот, с | Чем закрыт |
| --- | --- |
| 104,15 → 105,49 | `reader-viewport-transition reason=settled` |
| 110,32 → 110,76 | `…reason=settled` |
| 112,76 → 113,18 | `…reason=settled` |
| 150,83, 156,75, 211,27, 217,75 | **ничего**: ни `render-*` после заглушки, ни `settled` |

Первый провал — 150,83. До него было три удачных переключения размера страницы,
и каждое заканчивалось `whole-book-redraw-adopted` (105,29 / 110,43 / 112,85);
после 112,85 ни одного `whole-book-redraw-adopted` больше нет.

Причина видна в фоновой работе. Сборка целой книги идёт шагами
`engine-work-start/end work="Full document"`; в этом журнале они такие:

| Время, с | Длительность |
| --- | --- |
| 69,36 → 71,07 | 1 707 мс (сборка книги для 1264×1680, `full-document-ready pages=124` в 70,70) |
| 74,11 → 74,77 | 657 мс (пересборка для 1680×1264, `full-document-ready pages=66` в 74,67) |
| 150,56 → 150,84 | 274 мс (начало сборки, `full-build-stage stage=1`, дальше ступеней нет) |
| 44,40 / 44,69 / 50,28 / 126,42 / 153,18 / 157,43 / 207,75 / 212,63 / 218,77 | **0,7–1,3 мс** — `prepareFullDocument()` отвечает `None`, работы нет |

То есть с 153 с каждый проход фоновой работы, который должен был достроить книгу
нового размера, возвращался за миллисекунду. Отсюда обе наблюдаемые вещи:
`wholeBookRedrawPending()` остаётся истинным — заглушка `reason=whole-book-redraw`
ставится в 217,76 и не снимается; `full-document-ready` не появляется, поэтому
`whole-book-redraw-adopted` не срабатывает.

Ранние возвраты `prepareFullDocument()` (`src/engine/blaze/adapter/reader_source.cpp:2504`)
до этой сборки ничем не отмечались, поэтому по журналу нельзя отличить
`slicePages_ <= 0` / `windowFirst_ < 0` (не слайс) от `key == fullFailed_` (уже
падало) и от `cachedOnly && !hasParsedCopy()` (ожидание разобранной копии). Это и
закрывает патч 093.

Второй, независимый провал 092: страховки не сработали. `wake-refresh` в журнале
нет ни одного (пробуждение в 217,98 не дошло до `wakeReader()`), а
`reader-input-drop` в 222,24 и 223,65 записаны без `released=true` — потому что
предел в 3 с читал часы, которые перезапускал сам отчёт (не чаще раза в секунду).
Это закрывает патч 094.

## Патч 093 `093-whole-book-none-reasons`, только диагностика

| Событие | Где | Поля |
| --- | --- | --- |
| `full-document-none` | каждый ранний возврат `EngineDocument::prepareFullDocument()` | `reason` (`not-a-slice`/`failed-before`/`uncached-before`/`cached-slice`/`no-parsed-copy`), `slice_pages`, `fb2_startup_slice`, `window_first`, `source_missing`, `source_shared`, `engine_missing`, `key`, `full_failed_key`, `full_uncached_key`, `has_resized`, `cached_only`, `size` |
| `full-document-pass` | после вызова `prepareFullDocument()` из конвейера | `count_pass`, `cached_only`, `result` (`ready`/`stopped`/`none`), `whole_book_ready`, `whole_book_failed`, `memory_limited` |

Поля неполные намеренно: событие пишет только то, что доступно в точке возврата.

## Патч 094 `094-reader-search-guard-rails`, поведение

- Предел заглушки в `ReadingPage::event()` считает возраст самой заглушки
  (`transitionInputDrop`), а отчёт о вводе имеет отдельные часы
  (`transitionDropReport`). Через 3 с после появления заглушки ввод проходит, и
  это видно как `reader-input-drop released=true`.
- Цепочка доводки (20 × 250 мс) в конце снимает заглушку, которую не снял ни
  один кадр: `reader-viewport-transition reason=timeout`, `refresh()`.
- Отложенный поиск по всей книге запускается через 15 с ожидания
  (`search-deferred released=timeout`), чтобы счёт страниц, который не
  завершился, показывал строки, а не вечное ожидание.

Заглушка снимается по таймауту, а не по готовому кадру, — это страховка, а не
исправление. Настоящее исправление зависит от причины отказа, которую назовёт
`full-document-none` в следующем журнале.

## Что проверить в следующем прогоне

Тот же сценарий: `Sin City vol 5.kepub.epub`, около 15 перелистываний в
портретной ориентации, поворот в альбомную, затем обратно; желательно один раз
с уходом в спящий режим между поворотами (как в журнале `d41ccff`), и повторить
после перезапуска книги и устройства.

Ожидается в журнале: после каждого `rotation-blank-submitted` есть
`render-end`/`frame-ready` новой ориентации; `rotation-strand` не появляется;
`reader-input-drop` либо отсутствует, либо идёт с `released=true`; после
`standby-resumed` есть `wake-refresh` и следующий за ним `reader-refresh-phase`;
каждая заглушка `reason=whole-book-redraw`/`resize` закрыта `reason=settled`
(лучше) или `reason=timeout` (страховка); у каждого `full-document-pass` с
`result=none` есть парный `full-document-none` с причиной. Экран не остаётся на
служебной странице, а меню открывается после поворота.

## Прогон на устройстве `381332a` (патчи 093 + 094): поворот закрыт

Источник — `external/reports/381332a/diagnostics.zip`. Процесс 218 — после
перезагрузки устройства, процесс 215 — до неё; оба работали с
`Sin City vol 5.kepub.epub` и перезапускали книгу.

| Показатель | `acf4753` | `381332a` |
| --- | --- | --- |
| `rotation-blank-submitted` | 9 | 10 |
| `reader-viewport-transition reason=whole-book-redraw` | 8 | 10 |
| `reader-viewport-transition reason=settled` | 4 | 10 |
| `whole-book-redraw-adopted` | 3 | 8 |
| `rotation-strand` | 0 | 0 |
| `reader-input-drop` | 2 (без `released=true`) | 0 |
| `wake-refresh` | 0 | 1 (153,13) |

Все десять заглушек закрыты `settled`: 48,24 / 52,63 (процесс 215),
79,39 / 89,94 / 99,35 / 101,95 / 122,66 / 125,28 / 144,84 / 156,38 (процесс
218). Ни один поворот не остался со служебной страницей, ввод не отбрасывался,
после спящего режима пришёл `wake-refresh`. Сборка целой книги в этом прогоне
работала: `full-document-ready pages=124` (72,10, сборка из файла) и
`pages=66` (47,47 и 78,63, из кэша).

Приёмка пункта 17 по повороту комикса выполнена. Наблюдение на будущее: отказ
`full-document-none reason=no-parsed-copy` в 63,30 (процесс 218) остался
штатным — проход с `count_pass=true` через 9 секунд собрал книгу.

## Почему это не относится к пункту 9 (Hybrid)

Комикс открывался без Hybrid-сценария (`.kepub.epub`, режим разворота), в
журнале нет `fb2-startup-plan`/`hybrid-adoption`. Причина — в жизненном цикле
поворота и спящего режима, а не в разбиении книги на префикс и полный документ.

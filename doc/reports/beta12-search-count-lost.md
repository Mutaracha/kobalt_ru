# Поиск по всей книге: счёт страниц не начинается (сборка `381332a`)

Книга `118-1-HYBRID-A11.fb2` (554 991 символ), поиск по области «Вся книга»
сразу после открытия. Заглушка «Идёт поиск, дождитесь результата» появляется, но
строки не приходят: счёт страниц не начинается.

Источник — `external/reports/381332a/diagnostics.zip`, процесс 215.
Метки времени — `monotonic_ms`, округлены до десятых секунды.

## Хронология по журналу

| Время, с | Событие | Значение |
| --- | --- | --- |
| 67,75 | `opening-stage` 0…4 | книга открыта |
| 69,06 | `fb2-startup-plan` `slice=true`, 554 991 символ | открытие срезом |
| 69,72 | `fb2-startup-layout` `pages=44`, `slice_end=28131` | 44 страницы среза |
| 71,71 | `engine-work-start/end Neighbour pages and chapters` (85 мс), `completed=true` | соседние страницы готовы |
| 80,47 | `engine-work-start/end Neighbour pages and chapters` (0,3 мс), `completed=true` | второй проход |
| 80,98 | `panel-open panel=menu` | меню открыто |
| 89,30 | `search-deferred` `pages=44`, `whole_book_cached=false` | запрос отложен до счёта |
| 89,30–96,9 | — | ни одного `Page estimates`, ни одного `Full document` |
| 96,96 | `reader-hidden` | чтение закрыто |

`state.json` того же прогона: `book_fraction=0`, `pages=44`,
`whole_book_ready=false`, `whole_book_cached=false`. То есть книга осталась
срезом, а счёт не дошёл даже до первого прохода.

## Что означает отсутствие событий

`Page estimates` — имя фоновой операции, которая создаётся в
`ReaderSession::BookOpeningPipeline::refinePageEstimate()`
(`src/reading/book_opening_pipeline.cpp:586`) сразу после ветки «показана вся
книга». Её отсутствие означает, что функция не дошла до этой строки: либо не
вызывалась, либо вышла в ветке `bookFraction() < 0`. Второе исключено:
`book_fraction=0` в состоянии кадра.

Значит, не сработало продолжение, которое владеет счётом. Оно ставится в
очередь движка из `resumeIdleWork()` (`book_opening_pipeline.cpp:400-420`) и
проверяет два условия:

```
paginationCurrent = current() && paginationGeneration == generation
current()         = latest->load() == job && !lease->revoked()
```

`job` — ревизия кадра, с которой продолжение было поставлено. Любая новая
ревизия (перерисовка после открытия меню, набор запроса, обновление строки
состояния) делает `current()` ложным, и продолжение выходит молча, ничего не
запустив. Повторно счёт никто не просит: `requestPagination()` для этого не
годится, потому что на втором вызове заканчивается на
`background_->count.exchange(true)` — флаг уже взведён первым вызовом.

Отсюда и наблюдаемое: два прохода соседних страниц (они не зависят от счёта),
оба `completed=true`, и ни одного прохода счёта за 30 секунд.

## Сравнение с beta.11

Серия beta.11 собрана из того же репозитория и лежит в `platforms/beta11/`;
дерево собирается командой
`python3 scripts/prepare_source.py --version beta11 --output build/source-beta11`.

| Что | beta.11 | beta.12 (серия 010→096) |
| --- | --- | --- |
| Флаг счёта и его взвод | `src/reading/reader_session.cpp:1540-1552` (`paginationPending()`, `requestMenuPagination()` с `count.exchange(true)`) | `src/reading/book_opening_pipeline.cpp:317-347`, тот же код после переноса в `BookOpeningPipeline` |
| Продолжение, владеющее счётом | `src/reading/reader_session.cpp:3399-3470`, условие `!engine \|\| !current()` | `book_opening_pipeline.cpp:400-420`, то же условие |
| Поиск после открытия | сразу по срезу: `src/app/reader/window/reader_build.cpp:605` вызывает `session->search(...)` без ожидания | отложен до счёта (патч 090), ожидание в панели |

Вывод: механизм счёта в обеих сериях одинаковый, и потеря прохода есть в
beta.11 тоже. Отличие только в том, что в beta.11 поиск не ждёт счёта и потому
показывает строки сразу — без номеров страниц и выдержек (дефект, ради которого
сделан патч 090). Переносить из beta.11 нечего: исправление должно быть в
планировании счёта.

## Прогон `0f4e7cf`: проход запускается, но не считается

Источник — `external/reports/0f4e7cf/diagnostics.zip`, процесс 215, та же книга.

| Событие | Сколько | Что видно |
| --- | --- | --- |
| `pagination-request` | 8 | 67,45 (`already_armed=false`), затем 70,63 / 79,44 / 85,05 / 86,15 / 88,73 / 93,55 / 94,95 (`already_armed=true`) — работа взводится при каждом запросе |
| `pagination-entry` | 9 | у всех `generation_matches=true`, `frame_matches=true`, `lease_revoked=false` — продолжение запускается |
| `refine-entry` | 9 | у всех `book_fraction=-1`, `count=true`, `pages=44`, `whole_book_ready=false` |
| `refine-exit` | 9 | у всех `reason=whole-book` |
| `Page estimates` / `Full document` | 0 / 0 | счёт так и не начался |
| `search-first-batch` | 0 | строк нет |

Метки: 58,40 / 67,50 / 70,67 / 79,49 / 85,08 / 86,19 / 88,78 / 93,61 / 94,99.

Значит 095/096 сделали своё: запрос взводится, продолжение доходит до
`refinePageEstimate()`. Обрывается на первом же условии функции.

## Причина: отрицательный `bookFraction()` — не признак целой книги

`refinePageEstimate()` начинался с `if (engine->bookFraction() < 0)`: эта ветка
означает «показана вся книга», пишет кэш разбора и выходит. Но
`EngineDocument::bookFraction()` возвращает −1 в двух разных случаях
(`src/engine/blaze/adapter/reader_slices.cpp:861`):

* документ действительно покрывает всю книгу (`windowFirst_ < 0`);
* документ — стартовый срез FB2, и положение страницы внутри книги ещё не
  измерено: `textBefore(position()) < 0` или `spineItemText() == 0`.

Книга `118-1-HYBRID-A11.fb2` открывается стартовым срезом
(`fb2-startup-plan slice=true`, `fb2-startup-layout pages=44`, `slice_end=28131`),
то есть попадает во второй случай. Ветка забирала каждый проход себе, и счёт не
начинался никогда, сколько бы раз его ни просили.

Признак, которым пользуется остальной читатель, — `Engine::partOfBook()`
(`EngineDocument::partOfBook()`: стартовый срез или окно по элементам книги). Для
несрезовых документов он обратен `bookFraction() < 0`, для стартового среза —
нет. Отсюда правка 097.

## Ветка «показана вся книга» (патч `092-whole-book-count`)

`refinePageEstimate()` спрашивает `!engine->partOfBook()` вместо
`engine->bookFraction() < 0`; `refine-entry` дополнительно пишет
`part_of_book`. Комиксы и главные документы не меняются: для них условия
взаимно обратны.

## Прогон `f751c24`: поиск разрешается

Источник — `external/reports/f751c24/diagnostics.zip`, процесс 215, книга
`118-1-HYBRID-A14.fb2` (554 991 символ).

| Время, с | Событие | Значение |
| --- | --- | --- |
| 112,12 | `fb2-startup-layout` | `pages=44`, `slice_end=28131` |
| 115,90 | `refine-entry` | `part_of_book=true`, `book_fraction=-1` — срез больше не принимается за целую книгу |
| 122,47 | `pagination-request` | `already_armed=false`, счёт взведён |
| 123,06 | `panel-open panel=menu` | меню открыто |
| 135,84 | `full-document-ready` | `pages=681`, `from_cache=false`, `parks=1` — около 13 с от взвода счёта |
| 135,21 | `search-deferred` | запрос отложен (`pages=44`) |
| 136,55 | `search-first-batch` | `has_matches=true`, 1,3 с после запроса |
| 137,08 | `search-visible-details` | `rows=1` |
| 138,35 | `search-visible-details` | `rows=5` |
| 148,31 | `search-visible-details` | `rows=5` (повторное открытие панели) |
| 145,50 | `refine-entry` | `pages=681`, `part_of_book=false` → `refine-exit reason=whole-book` — целая книга уже на экране |

Приёмка пункта 9.1 по журналу выполнена: заглушка, затем счёт, затем строки.
Номер страницы приходит с подробностями находки (`search-visible-details`
считает разрешённые строки), поэтому `rows=5` означает пять строк с номерами.

## Лишние проходы после готовности (патч `092-whole-book-count`)

В том же прогоне, сразу после готовности книги, с 136,28 по 136,67 прошло
восемь проходов `refine-entry` с растущим `queued_work` и `refine-exit
reason=not-wanted`. Выход «работу больше не ждут» вызывал `resumeAfterWork()`,
тот ставил новый проход и отменял уже запущенный; два прохода шли по очереди,
пока не сменилось поколение. Теперь этот выход просто возвращает управление:
при `not-wanted` работу ведёт либо более новый запрос, либо книга закрывается.
Два других повтора (кэш целой книги и `Stopped` после поворота страницы) не
тронуты.

## События продолжения счёта (патч `092-whole-book-count`)

| Событие | Где | Поля |
| --- | --- | --- |
| `refine-entry` | начало `refinePageEstimate()` | `book_fraction`, `pages`, `count`, `whole_book_ready`, `whole_book_failed`, `queued_work` |
| `refine-exit` | возвраты, которые раньше молчали | `reason` (`whole-book`/`measure-lost`/`not-wanted`), `count`, `cache_first`, `more`, `redraw_wait` |
| `pagination-entry` | продолжение, владеющее счётом | `engine`, `frame_matches`, `generation_matches`, `generation`, `live_generation`, `lease_revoked`, `count` |

## Планирование счёта (патч `092-whole-book-count`)

- `requestPagination()` взводит работу при каждом вызове, а не только флаг:
  потерянный проход возвращается следующим же запросом.
- Проход счёта привязан к книге и номеру запроса (`paginationGeneration`,
  живая аренда источника), а не к ревизии кадра. Перерисовка, открытое меню и
  набор запроса больше не убивают проход; работу сборки по-прежнему прерывает
  движок, который паркует её при появлении работы в очереди.
- Проход, который не смог запуститься (движок занят, кадр не тот), повторяется
  до 20 раз по 500 мс (`BackgroundWork::paginationRetries`); повтор
  прекращается при закрытии книги.
- Запасной запуск поиска сдвинут с 15 с до 45 с: книга на 554 991 символ
  считается на устройстве около 17 с, прежний предел срабатывал раньше
  готовности.

## Что проверить дальше

1. Глазами: строки в панели поиска с номерами страниц и переход по строке на эту
   страницу.
2. В журнале на сборке с 098: после `full-document-ready` не должно быть серии
   проходов с `refine-exit reason=not-wanted` (в `27be5b5` их было восемь за
   0,4 с).

Отдельно стоит помнить: `bookFraction()` у стартового среза FB2 остаётся
отрицательным до измерения текста. Это влияет только на показ доли книги; счёт и
сборку целой книги эта величина больше не решает.

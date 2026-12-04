# Отдельный функциональный аудит Hybrid FB2 на beta11

## Рамки и инварианты

Запрос пользователя: исправить оставшиеся prefix/adoption расхождения и проверить,
какие расчёты Hybrid предполагают EPUB spine и могут ошибаться на FB2.
Источники: upstream `9f74370f`, полный fork stack; входы — обе книги архива
`FB2-034-test-inputs.zip`, пользовательская «Бойня номер пять» из `21db7e9`,
синтетическая FB2 с12 главами, повторными ссылками и длинной сноской.
Оригинальные книги/логи не изменяются.

Пользователь подтвердил правильность TOC-переходов15964269. Старт полного расчёта
после **трёх перелистываний без изменения оформления** оставляем; скорость на
другой книге устроила. Ни scheduler, ни quiet interval этим аудитом не меняются.

Три разных состояния нельзя смешивать:

1. **Prefix:** весь XML разобран, но вёрстка основного body ограничена;
   note bodies сохраняются для ссылок и нижних сносок. `windowFirst_ == -1`
   здесь НЕ означает полноценную вёрстку всей книги.
2. **Full ready:** отдельный полный документ готов; prefix ещё показан.
   Точные числа берутся из full по исходной привязке, не по локальному номеру страницы.
3. **Adopted:** полный документ принят с сохранением исходной позиции.

Критерий: собственный Accurate той же книги, размера viewport и настроек.
Не сравниваем количество страниц разных настроек и не выдаём CI за hardware test.

## Подтверждённые ошибки и изменения

| Область | Ошибка/следствие | Исправление |
|---|---|---|
| TOC boundary | Native pointer `(section,0)` и XPath `(section,-1)` сравнивались как разные начала: после TOC jump показывалась предыдущая глава | Уже исправлено15964269: индекс использует опубликованный XPath. Пользователь подтвердил |
| Глава после background count | Guard `windowFirst_<0` исключал FB2-prefix из exact chapter query; UI подставлял whole-book rough item | Уже исправленоb9fc057e: Pending → Exact из full до перелистывания |
| Граница читаемого prefix | `laidOutPages/2` захватывала концевые примечания при нижних сносках off; страницы после среза main body не равнялись Accurate | Поиск безопасного начала блока в main body; note anchors отбрасываются через `textBefore()`. При отсутствии границы — штатное расширение slice, не произвольная половина списка |
| Adoption исходного anchor | Совпадение строк anchor позволяло не восстановить фактическую страницу full document на самом первом открытии | Для FB2-prefix явно восстанавливаем anchor через `goTo` перед adoption, даже при совпадении строк |
| Слова, объём основного текста, база для времени | Нативный prefix попадал в whole-DOM counter из-за отсутствия EPUB window; временная render invisibility могла занижать total | До full возвращается неизвестный count, после готовности используются full word counts и full bounded range; graph/total публикуются вместе. Не сохраняем partial total как точный |
| Ручные main-text marks | `spineItemIndex(FB2 XPath) == -1` делал настоящие native ranges невалидными | Проверка порядка native DOM pointers внутри FB2 body; сохраняются открытые начало/конец, отклоняются reversed/equal/unresolved/metadata ranges |
| Конец выбранной главы | `afterChapter()` ожидал следующий EPUB item | Для FB2 возвращается следующий peer/ancestor TOC anchor или открытый конец книги, без выдуманного DocFragment |
| Невёрстанные главы | Индекс отбрасывал `page<0` как EPUB placeholder, хотя native FB2 содержит разрешимый полный source DOM | Для prefix сохраняем source positions в индексе независимо от наличия страницы |
| Поиск до full | Короткие шаги подготовки search могли видеть временно скрытые off-slice blocks | На время source scan восстанавливаем source methods через KoblazeSourceText только для FB2-prefix; не запускаем eager full build ради поиска |

Не всякое упоминание EPUB в общем коде — ошибка. Изменения ограничены native FB2
ветками, кроме повторного использования штатного безопасного алгоритма cutSlice.
EPUB окно продолжает использовать прежние spine maps/placeholders.

## Реестр остальных расчётов и границ применимости

| Функция/потребитель | Что проверено по исходникам | Проверка и статус |
|---|---|---|
| `roughPages`, book page/total | Native branch ждёт full и резолвит source anchor; rough item обозначает всю книгу, НЕ главу | Total/precision сравниваются с Accurate в publication test; chapter UI обязан использовать отдельный Pending/Exact |
| `bookFraction`, % и завершение | До exact — доля символов main body, а не точная доля страниц. ReaderSession.progressPercent при готовых counts использует pages | Это намеренная оценка, не превращать её в exact page count. Прямое чтение source fraction и page-based UI процента могут различаться |
| `pageInfo` | Prefix/window возвращает Pending, не выдаёт локальный total за whole book | Намеренный контракт. Background UI использует rough/exact publication, а не фиктивный exact PageInfo prefix |
| `refinePageEstimate`, map/record | При отсутствии EPUB window возвращает no-more; native prefix не сериализует EPUB estimate record | Дополнительный EPUB map для FB2 не создаём. Полный native count готовится отдельным документом |
| `bookPages`, `wholeBookPages`, range endpoints | FB2-prefix делегирует full; до готовности неизвестно. Exclusive end сохраняется | Сравнение bounded page ranges с Accurate, в том числе до adoption |
| `wholeBookPageCount`, `wholeBookChapters` | Native branches не берут локальные prefix totals/TOC pages как итоговые | Prefix total0, full total и whole TOC проверяются |
| TOC/ticks | Ticks строятся из wholeBookChapters/wholeBookPages после ready; native XPath не интерпретируется как spine number | Статический путь проверен; отдельного screenshot теста рисунка полосы нет |
| `mainTextHints` | EPUB package-based auto detection не имеет данных для raw FB2; возвращается отсутствие автоматической подсказки | Сохраняем default range. Не изобретаем автоотсечение notes по имени формата; ручные границы теперь native-aware |
| Chapter title / scopes | В полном FB2 source positions разрешимы и без layout pages | Новая source regression: title поздней главы; Book search находит marker12, Chapter search первого раздела — нет |
| `goTo`, `showSliceOf`, `goToFraction`, turn boundary | Native выход из prefix продвигает до полного документа; fraction0 остаётся prefix | Existing coldPrefixExperiment, origin/frame, fraction-jump assertions |
| Full count cancellation / close | Pending build не заменяет видимый prefix и не сохраняется как полный layout | Existing bounded-stop, parked-close/reopen tests; не возвращаем закрытый process-cache probe |
| Parsed layout cache | Prefix не пишет свой layout под whole-book fingerprint; после full сохраняется именно full | Existing cold/warm count/cache regression. Это проверка инварианта, не переоткрытие принятой пользователем проблемы кэша |
| Fonts/publisher page maps | Возможность определяется доступными ресурсами; нет приведения FB2 к EPUB capabilities | Ранее принятый format/capability gate сохраняется |
| Нижние сноски / nonlinear | Full native renderer формирует нумерацию; prefix держит зависимости. Нельзя судить только по выключенному guard | Strict matrix inpage on/off × hide on/off; те же настройки у Accurate |
| Columns, rotation, reflow | Full key включает layout/settings; для других настроек full не считается готовым | Общий код просмотрен; полного native combinatorial pixel matrix columns×rotation×all typography здесь нет |
| Sync/native progress | Путь не переписывался. Source XPaths и положение сохраняются | Не утверждаем поддержку EPUB-only native location codec для FB2; hardware sync audit не входил |

## Динамические gates

- `chapterCountBeforeAdoption`: приложенная книга, позиции до turns и после3 turns;
  Pending words/chapter до full, exact chapter/word totals и bounded words/pages,
  native ranges, whole TOC до adoption; тот же anchor и count после adoption.
- `strictNotesCorpus`: все читаемые prefix-кадры синтетической книги, все её кадры
  после adoption; обе реальные книги — все читаемые prefix-кадры и ограниченная
  выборка итоговых кадров. Во всех случаях inpage on/off × hide on/off.
- Source search: поздняя глава/marker12 до full, scoped исключение другого раздела,
  отсутствие движения/неявного full build из-за source запроса.
- TOC chapter9: первый и повторный jump, сразу и после перелистывания, оба режима.
- EPUB differential safety: отдельные upstream chapter-parity scenarios
  `whole-book words`, `exclusive endpoints`, `contents list`.
- Существующие locale/UI/notes/lifecycle/alignment/beautifier suites не удалены.

## Результаты

Первый полный прогон **ebce471c**, [CI46697412371](https://github.com/Mutaracha/kobalt_ru/actions/runs/46697412371):
**все4 jobs PASS**, в том числе ранее падавшие strict prefix pixels и lazy-anchor
adoption, а также words/ranges/publication/TOC tests. Linux5m21s, Qt5 4m08s.
Локальные Python tests14 PASS, экспорт всех7 слоёв успешен.

Итоговый расширенный source-search/EPUB safety прогон **061a46c7**:
[CI46698908830](https://github.com/Mutaracha/kobalt_ru/actions/runs/46698908830)
— **все4 jobs PASS**, Linux6m09s, Qt5 4m04s. Пройдены новые source-search и native
chapter-index проверки, три отдельные EPUB chapter-parity scenarios и весь
существующий scoped ctest после строгого FB2 executable. Прежний fail assertion
не отключён и не заменён допуском на пиксели.

Пакеты **061a46c7**, device unverified:
- [малый reader update без шрифтов](https://github.com/Mutaracha/kobalt_ru/actions/runs/46698908830/artifacts/15515356430);
- [полный Qt5 NV Sable](https://github.com/Mutaracha/kobalt_ru/actions/runs/46698908830/artifacts/15515136819).

Малый вложенный ZIP содержит reader library, manifest, version с теми же путями,
что полный; совместимые ресурсы требуются по manifest. provenance только снаружи
в build artifact, не копируется на устройство. Изменений bootstrap/fonts нет.

### Проверка на устройстве (ещё не выполнена)

1. Установить пакет после закрытия Kobalt, предварительно сохранив резервную копию.
   Не удалять пользовательские книги, профили, позиции или кэш ради проверки.
2. На копии книги без сохранённой позиции открыть Hybrid, перелистнуть3 раза,
   дождаться ready. Сверить остаток главы ДО следующего turn, затем после него.
3. Повторить TOC jump в главу9 и назад, затем сравнить с Accurate при неизменных
   font/viewport/settings. Отдельно inpage on/off; не сравнивать числа между этими
   разными настройками.
4. На свежем prefix попробовать поиск редкого текста из поздней главы и scope
   текущей главы; позиция не должна меняться от самого поиска.
5. Выбрать ручные начало/конец основного текста, проверить сохранение после
   закрытия/открытия и перерасчёта. Полосу ticks и время чтения проверить визуально:
   CI проверяет исходные числа/привязки, а не все hardware chrome pixels.

## Что этот аудит не доказывает

- Это не полный differential corpus upstream-vs-fork и не доказательство отсутствия
  всех возможных ошибок. Сравниваются выбранные книги/настройки своего форка.
- Числа из CI не обязаны совпадать с устройством при другом viewport/font/layout.
- Не измерено новое ускорение beta11; нет обещания ускоренного открытия сохранённой
  середины или полноценной секционной модели FB2.
- Новые runtime изменения требуют пользовательской проверки на ридере. Прежнее
  подтверждение15964269 не распространяется на эти правки автоматически.

# Beta11: применимость доработок FB2/comics относительно EPUB

## Статус и рамки

Статический аудит экспортированной beta11 серии, этапы2–3: UI → session → engine. Это не завершённая
регрессионная приёмка и не основание автоматически удалять опции. Цель — выявить
неприменимые функции и лишние изменения форка, сохранив общие функции EPUB.
Переводы вынесены отдельно в `beta11-translation-review.md`.

Пользователь подтвердил, что страницы в меню работают: вопрос доступности закрыт,
новых исправлений этой функции не требуется. Подтверждены основные функции и
сохранение позиции после установки beta11; это не приёмка всей матрицы ниже.

## Какие из 27 конфликтных файлов непосредственно затрагивали FB2/comics

27 — количество файлов с текстовыми конфликтами, не количество ошибок.
Полный исходный перечень и diff есть в `beta11-conflict-review.md`.
Ниже выделены изменения, относящиеся к поставленному вопросу.

| Файл | Что объединено | Что проверить регрессией |
|---|---|---|
| `src/engine/blaze/adapter/engine_document.cpp` | Новый движок beta11 + FB2/comics rendering, cache identity, настройки и общий PageDrawBuffer | FB2 текст/картинки/сноски, включение/выключение comics, EPUB при comics off |
| `src/engine/blaze/adapter/engine_document.h` | Соответствующие engine declarations и общий draw buffer | Совместимость cold/full документа и preview |
| `src/engine/blaze/adapter/reader_alignment.cpp` | Numeric element IDs beta11 с FB2 semantic exclusions | Не применять выравнивание обычного текста к заголовкам, стихам и декоративным блокам |
| `src/engine/blaze/adapter/reader_beautifier.cpp` | Numeric element IDs beta11 с FB2 semantic exclusions | Нормализация обычного текста без порчи структуры FB2 и EPUB |
| `src/engine/blaze/adapter/reader_source.cpp` | Raw FB2 path с новым EPUB resource/source handling | FB2/FB2.zip vs EPUB, выбор документа и ресурсов, отсутствие EPUB spine у FB2 |
| `src/reading/reader_session.cpp` | Beta11 session lifecycle с Hybrid/comics/позициями форка | Переход prefix→full, anchored preview, нулевая доля позиции и сохранение места |
| `src/reading/appearance_settings.cpp` и `.h` | Comics preference и новые beta11 layout keys | Смена comics инвалидирует layout; несвязанные UI settings не меняют layout |
| `src/reading/features.h` | Comics/DarkMode форка с новым MenuBookProgress | Скрытие кнопки не меняет сохранённый режим и не ломает новые flags |
| `src/app/reader/settings/appearance_panel.cpp` | Fork controls в новых beta11 widgets | Применение/отмена layout и comics |
| `src/app/reader/settings/settings_panel.cpp` | Fork controls и новые настройки beta11 | Доступность общих опций; не выдавать EPUB-only возможности за FB2 |
| `src/app/reader/window/reader_build.cpp` | Comics/dark toolbar и settings bindings с новой компоновкой | Кнопка comics, preview и актуальные bindings |
| `src/app/reader/window/reader_refresh.cpp` | Новое refresh API + fork preview/graphics policies | После comics off не остаётся graphics refresh; sleep/обычный EPUB не регрессируют |
| `src/engine/blaze/crengine/src/lvfntman.cpp` | Объединение font engine | Общая типографика FB2/EPUB; не FB2-exclusive изменение |

Конфликты manifest/fonts/build/About/interface styles/navigation не являются сами
по себе правками FB2-парсера. Часть затрагивает общую инфраструктуру и потому может
косвенно влиять на FB2. Нельзя считать весь файл fork-only логикой: diff содержит
также новые upstream API и массовые objectName changes.

## Матрица применимости

| Функция | EPUB | FB2 | Вывод первичного аудита |
|---|---|---|---|
| Страницы издателя | Только при наличии document-provided page map | В текущем FB2 пути такой EPUB page map не предоставляется | Не синтезировать «издательские» страницы для FB2; кандидат на capability-based UI |
| Список страниц издателя в оглавлении | При непустом printedPages | Обычно пуст | Уже проверяется непустой список перед добавлением пункта |
| Страницы рендера, прогресс книги/главы, статус меню | Да | Да | Не смешивать с номерами издателя и не удалять для FB2 |
| Скрытие nonlinear fragments | EPUB spine может содержать linear=no | Второй и последующие body также могут быть non-linear flows | **Применимо к FB2. Не скрывать по формату.** Первоначальная гипотеза об EPUB-only опции опровергнута проверкой renderer |
| Авторские/встроенные шрифты | EPUB может содержать CSS @font-face | Обычный FB2 не содержит EPUB font resources | Проверять реально доступные embedded families, не только расширение файла |
| Publisher CSS / авторское оформление | CSS и структура EPUB | Собственная структура FB2 + readerFb2Css и возможное оформление документа | Не убирать весь блок «авторское»: сначала разделить внешние ресурсы EPUB и базовый стиль FB2 |
| Нормализация светлых начертаний/цвета/размера | Может менять publisher CSS | Зависит от реально применённых стилей FB2 | Не объявлять неработающей по одному формату; нужны сравнимые fixtures |
| Сноски внизу страницы | При распознанных ссылках/нотах | Семантические FB2 note links/sections | Общая UI опция, разные источники семантики; сохранять оба пути |
| Переносы, интервалы, отступы, поля, выравнивание, вдовы/сироты | Да | Да | Общие engine функции; FB2 exclusions должны быть минимальными и покрываться тестами |
| Изображения, comics, графическое обновление | Возможны image-heavy EPUB | Возможны иллюстрации/FB2 comics | Определять по содержимому/режиму, не приравнивать comics к FB2 |
| Hybrid startup | EPUB имеет spine/resource модель | Raw FB2 может стартовать prefix slice → full | FB2-specific guards нужны здесь; нельзя механически унифицировать с EPUB |
| Поиск, закладки, аннотации, KOSync | Да, с условиями сервиса/книги | Да, с условиями сервиса/книги | Формат не является основанием отключать; позиции и sync требуют отдельных тестов |
| Синхронизация с Nickel | Зависит от записи и поддержки книги устройством | Зависит от записи и поддержки книги устройством | Не обещать одинаковую поддержку только по успешному локальному чтению |

## Доказательства в коде и найденный риск

- `src/engine/blaze/adapter/engine_document.cpp::printedPages()` требует
  `getPageMap()->isDocumentProvided()` и fragment paths `#_doc_fragment_…`.
  Это не расчёт количества экранов книги.
- `src/app/reader/window/reader.cpp::showChapters` добавляет `PrintedPages`
  только при непустом `session->printedPages()`.
- `src/app/reader/window/reader_p.h::publisherPagesEnabled()` в проверенной серии
  читает глобальную preference `publisher_page_numbers`, **без capability check**.
  `settings_panel.cpp` создаёт соответствующую опцию в общих настройках.
  Поэтому одного отсутствия списка страниц недостаточно: нужно проверить, как
  глобально включённая опция ведёт себя после перехода EPUB→FB2, включая слова,
  bookmarks, search и KOSync labels. Это кандидат на исправление, не доказанный
  аппаратный дефект.
- `reader_source.cpp` явно разделяет raw FB2 и ZIP/EPUB; есть отдельная FB2 cache
  identity и комментарий об отсутствии EPUB spine. Нельзя просто отключить весь
  общий cache/layout код для FB2.

## Следующий согласуемый шаг — без текущего удаления функций

1. Добавить/проверить per-book capability «есть реальные publisher pages» вместо
   грубой проверки расширения. В общих настройках оставить preference как выбор
   для поддерживаемых книг; для неподдерживаемой книги показать причину и fallback.
2. Не ограничивать nonlinear по формату: FB2 secondary bodies поддерживаются renderer. Проверить подпись/описание и embedded-font fallback вместо удаления controls.
3. Матрица fixtures: EPUB с page-list/без page-list; FB2 text/notes/images;
   FB2.zip; image-heavy EPUB; тот же профиль EPUB→FB2→EPUB с включённой глобальной
   настройкой. Проверить labels, jumps, bookmarks, search, KOSync и позиции.
4. Для каждого fork изменения отметить: необходимо из-за FB2 семантики / общее
   исправление / уже решено upstream / устарело. Удалять только с regression и
   сохранением EPUB поведения. Этот первый аудит ещё не доказывает отсутствие
   всех лишних изменений форка.

## Отдельное решение по Sable и пакетам

Пользователь выбрал NV Sable, не KF Sable. Серия переключена на NV Sable;
сохранённый KF Sable в RU role migration становится alias NV Sable. Четыре
supplied KF файла удалены из патча/manifest и отдельное acknowledgment убрано;
upstream NV Sable и его лицензирование остаются. Старые пользовательские файлы
автоматически не удаляются. Старый beta10 baseline не изменяется.

Collector дополнительно экспортирует reader `kobalt.so` отдельным небольшим
артефактом с manifest/version/provenance и SHA256. Это не системный bootstrap и не
автономный установщик. Замена без ресурсов допустима только при точном совпадении
всех asset hashes установленного пакета; переход Sable требует полного пакета.
CI новой серии необходимо проверить отдельно.

## Этап 2: подтверждённые выводы и исправление первоначальных гипотез

### A. Nonlinear — НЕ EPUB-only

В `src/engine/blaze/crengine/src/lvrend.cpp`, перед `newSequence(true, ...)`,
прямо описаны оба источника: EPUB `<DocFragment NonLinear>` **и второй/последующие
`<body>` FB2**. Общий renderer читает CSS hint `NON_LINEAR`, а не расширение книги.
`reader_source.cpp::nonLinearSpineItems()` действительно работает со spine для
оптимизации EPUB windows, но это не весь механизм скрытия nonlinear flows.

**Решение аудита:** не добавлять FB2 gating и не удалять этот control. Это
исправление предыдущей гипотезы в отчёте, а не новая правка runtime. Нужна отдельная
регрессия навигации к notes body и возврата, а не только факт успешного открытия.

### B. Publisher pages: поведение глобальной опции и fallback

Прослежена цепочка:

1. `settings_panel.cpp`: control в общих системных настройках.
2. `reader_settings.cpp`: сохранение глобального `publisher_page_numbers`;
   `syncLocationUnits()` задаёт `useScreens` спискам закладок, поиска, слов и scrubber.
3. `reader_p.h::publisherPagesEnabled()`: глобальный выбор, не признак наличия map.
4. `ReaderSession::setPublisherPageNumbers()` вызывает дополнительный `request()`
   только если layout готов и `frame.printedPages` не пуст.
5. `EngineDocument::printedPages()` возвращает только document-provided map;
   `Reader::showChapters` не показывает пустой список издательских страниц.
6. `header_footer.cpp` содержит различение printed page и экранов; отсутствие map
   само по себе не означает, что переключатель обязательно сломан или лишний.

**Уточнение к предыдущей рекомендации:** не отключать глобальную настройку при
открытии FB2 и не затирать пользовательский выбор для EPUB. Это общий выбор единиц
с предусмотренным fallback на экраны. Возможный per-book capability нужен для
объяснения текущего режима, а не для удаления опции. Пока нет доказательства,
что требуется функциональная правка. Проверка UI labels после смены книг ещё нужна.
Особенно нельзя принимать пустой map до окончания Hybrid loading за окончательное
отсутствие capability и переключать режим на каждом промежуточном frame.

### C. Встроенные шрифты: fallback уже предусмотрен

`reader_source.cpp` устанавливает `source_->embeddedFonts = 0` для FB2.
`reader_build.cpp::showSettingsFonts` читает `embedded_font_count`: при нуле
показывает `reader.no_embedded_fonts` + `reader.uses_default_font` вместо счётчика.
Значит, отсутствие embedded font у FB2 **не делает весь пункт авторского шрифта
бесполезным**: он описывает fallback и позволяет сохранить общий выбор.

**Решение:** не добавлять ещё один форматный control и не убирать весь пункт.
Кандидат на проверку: EPUB с embedded fonts → FB2 → EPUB на одном движке и профиле,
чтобы FB2 не наследовал чужие font resources/count. Для FB2 уже есть engine assert
`embeddedFontCount() == 0`; новый набор проверок сохраняет его для обеих nonlinear
настроек. Это не тест всех custom FB2 stylesheets и не гарантия корректности любого файла.

### D. Сноски: не создавать второй FB2 переключатель

`reader_fb2.h` прямо задаёт границу: canonical upstream `inpage_footnotes` владеет
политикой notes. В `appearance_settings.h::migrateLegacyNotes` старый
`fb2_inpage_footnotes` переносится однократно, только если canonical значение
невалидно/отсутствует, после чего legacy key удаляется. В `engine_document.cpp`
чтение и изменение идут через canonical key.

**Решение:** оставить миграцию старых профилей, не возрождать legacy setting и не
добавлять FB2-only UI дубль. Специфичными остаются распознавание FB2 note links,
числовых заголовков и semantic exclusions — это не дублирование самой настройки.

## Регрессии и фактический объём проверки этапа 2

В `tests/model/fb2_engine.cpp` добавлены проверки:

- raw FB2 не получает publisher page map/label;
- FB2 открывается с `hide_nonlinear_fragments` и false, и true, при этом не
  приобретает embedded fonts или publisher markers;
- EPUB без page-list после повторного использования движка с FB2 не приобретает
  мнимые publisher markers.

Upstream `tests/model/epub_compatibility.cpp` уже проверяет положительный NCX
page target `xiv`, переход к нему и пустой результат без page-list. Новые FB2
assertions дополняют, а не заменяют эти EPUB проверки. Новые C++ assertions ждут CI;
здесь нет утверждения, что выполнена вся UI/device матрица.

Следующий этап аудита: navigation/notes возвращение и позиции в FB2 nonlinear;
EPUB с реальными fonts/page map → FB2 на одном reader/profile; таблица каждого
FB2/comics fork hunk с решением keep/drop и upstream эквивалентом. Удалённых runtime
функций по этому аудиту пока нет: две ранние идеи для gating оказались лишними.

## Исправление сборки и малый пакет

CI46396512054 остановился при configure: после удаления KF Sable не обновили
хеш `fonts/ebook-supplemental.json` в runtime asset manifest. Хеш и размер исправлены;
локально проверены size/SHA25669 доступных исходных assets,13 Python tests и применение
всех семи патчей. Архивные upstream fonts и новые C++ regression проверяет новый CI.

Малый артефакт теперь содержит внутренний `Kobalt-ru-beta11-reader-update-qt5.zip`
с полными путями `.adds/kobalt/releases/current/...` и provenance. Это позволяет
распаковать ZIP в корень устройства с объединением папок **после проверки
совместимости ресурсов и bootstrap**. Внутренний ZIP сохраняет скрытую `.adds`
при загрузке артефакта. Это не универсальный patcher и не проверка совместимости
на устройстве; при переходе KF→NV Sable нужен полный пакет.

### Результат проверки этапа 2

[CI46402555369 PASS](https://github.com/Mutaracha/kobalt_ru/actions/runs/46402555369),
commit `f87cb29bed21fc9b72fca3223bfd696b79846729`: audit, OTA safety, Linux
scoped regressions (включая прямой запуск fb2-engine с новыми assertions), Qt5 build,
refresh regression и installer validation. Это scoped tests workflow, не запуск
всех upstream CTest suites и не device acceptance нового пакета.

- [Полный пакет с NV Sable](https://github.com/Mutaracha/kobalt_ru/actions/runs/46402555369/artifacts/15370492300).
- [Малый reader ZIP, без шрифтов](https://github.com/Mutaracha/kobalt_ru/actions/runs/46402555369/artifacts/15370512119), около7MB.
  Для перехода с установленного первого кандидата нужен полный пакет: resources изменились.
- Runtime переводы в этой сборке прежние: новые формулировки остаются предложениями
  в последней колонке translation-review, ожидают согласования.

## Этап 3: согласованный перевод и переходы EPUB ↔ FB2

Согласованная последняя колонка translation-review применена к runtime RU.
Во всём ru.strings устранены формы существительного «читалка» (включая старый
kosync.reader_timeout); глаголы «читали» сохранены. Две длинные строки сокращены,
heart credit проверяется в locale regression. Таблица сохраняет исходную колонку
первого кандидата для истории. Важно: assets/CMakeLists.txt компилирует RU строки
в kobalt_strings_ru.inc, затем в reader library; отдельный ru.strings не является
runtime asset. Поэтому перевод обновляется малым reader ZIP при совместимых
ресурсах; полный пакет нужен при изменении шрифтов (например, KF→NV Sable),
а не из-за самого редактирования текста.

### Добавленные regression tests (CI46414101211 PASS)

- `fb2-engine::noteNavigationRoundTrip`: 4 сочетания hide_nonlinear_fragments ×
  inpage_footnotes. Настоящая FB2 note link → preview HTML обоих абзацев → явный
  переход к target → возврат к сохранённому anchor. Проверяются отсутствие сдвига
  при preview и одинаковый исходный кадр после возврата. Это engine-level roundtrip,
  не имитация нажатия аппаратной кнопки Back или popup-кнопок интерфейса.
- `fb2-engine::publisherCapabilitiesRoundTrip`: один EngineDocument повторно
  открывает EPUB с реальным TTF и NCX page target xiv, затем FB2. Два цикла.
  Проверяются положительные EPUB font count/page label и их отсутствие у FB2.
- `lifecycle.publisherCapabilitiesAcrossFormats`: один host и профиль, последовательность
  EPUB → FB2 → EPUB → FB2 с обычным закрытием, **новыми sessions на открытии**.
  Две строки данных: глобальная настройка publisher numbers off/on. Проверяются
  embedded_font_count, page map и сохранение глобального выбора, отдельные позиции
  обеих книг после повторного открытия. Fixture использует Accurate: Hybrid prefix
  поведение покрыто ранее существующими отдельными тестами, но не этой новой матрицей.

Положительный EPUB fixture содержит встроенный настоящий Instrument Serif из
проверяемых runtime assets и NCX page target, а не мнимые metadata counters.
Новый lifecycle test добавлен в CMake и scoped beta11 workflow; engine тест
запускается этим workflow напрямую. Ни одна пользовательская функция не удалена.

### Границы аудита

Новые тесты направлены на потенциальное наследование EPUB-only ресурсов/labels,
а не на запрет общих controls для FB2. После CI нужно отдельно сверить реальные
popup/back UI и отображаемые подписи «страница/экран» на устройстве. Пока не проверен
каждый fork hunk на эквивалент новой upstream реализации; blanket cleanup не делаем.

### Итог этапа 3

[CI46414101211 PASS](https://github.com/Mutaracha/kobalt_ru/actions/runs/46414101211),
сборочный commit `812a3aee7d81f3d278a118102f0888179f1ee7de`:

- audit + OTA safety PASS;
- Linux compile и scoped regressions PASS, включая прямой fb2-engine с четырьмя
  note combinations и повторным EngineDocument EPUB→FB2, а также обе строки данных
  lifecycle.publisherCapabilitiesAcrossFormats;
- approvedBeta11Copy locale assertions PASS;
- Qt5 build, refresh regression и validation полного installer PASS.

В новых проверках не обнаружено дефекта runtime, требующего удаления функции.
Исправления в ходе запуска относились к регистрации test area/include и тестовому
использованию API: `printedPageLabel` принимает source position, поэтому NCX link
сначала разрешается через goTo, затем используется document.position(). Передача
сырого navigation target вместо source position была ошибкой нового теста.
Это важное различие для дальнейшего аудита jumps, не повод менять рабочий engine API.

Пакеты с согласованным переводом:

- [Полный Qt5 ZIP](https://github.com/Mutaracha/kobalt_ru/actions/runs/46414101211/artifacts/15376217944).
- [Малый reader ZIP](https://github.com/Mutaracha/kobalt_ru/actions/runs/46414101211/artifacts/15375853644), около7MB.
  Переводы скомпилированы в reader library. Если уже установлен полный NV Sable
  кандидат из CI46402555369, ресурсы в этом изменении не менялись; можно использовать
  малый ZIP с теми же путями и manifest. Если остаётся первый KF Sable кандидат,
  нужен полный ZIP для перехода на новые ресурсы. Bootstrap в этом этапе не менялся.

Устройство после этого изменения ещё не проверено. Не заявляем полный прогон
всех upstream tests. Следующий незакрытый участок — реальные note popup/Back UI,
подписи страницы/экрана и построчное сопоставление оставшихся FB2/comics fork hunks
с новой upstream реализацией (keep/drop только с regression evidence).

## Этап 4: настоящий popup и Return UI; срез fork-интеграции

Пользовательский screenshot поиска выявил языковой дефект «Сейчас поиск: всей
книге». Runtime исправлен на «Область поиска: Вся книга»; выбор настройки теперь
«Область поиска» с именными «Вся книга» / «Текущая глава». Код и границы поиска
не меняются. Подробности в translation-review, добавлен RU UI regression на все4
области, а не только замена одной фразы на screenshot.

### Новый lifecycle.fb2NotePopupRoundTrip

Вместо одного engine.goTo тест проходит реальный input path Canvas → ReadingPage
→ openLink → LinkPanel:

1. Четыре сочетания inpage_footnotes × hide_nonlinear_fragments; последнее записано
   в per-book state (не ошибочно в общие preferences).
2. Реальная FB2 l:href/type=note ссылка, отдельный notes body после100 абзацев.
3. Нажатие ссылки открывает видимый linkPanel и не меняет source position.
4. Нажатие linkClose закрывает popup без сдвига позиции.
5. Повторное открытие, нажатие linkOpen («Показать в книге») меняет позицию на note.
6. Нажатие видимого Return control через Canvas возвращает исходный anchor.
   Допустимы реальные варианты UI scrubberReturn/navigationLinkReturn/linkReturn:
   они все связаны с одной обработкой возврата, private Reader methods не вызываются.

locateLink используется только для получения координаты видимой ссылки;
навигация выполняется mouse events. Семантический HTML обеих note paragraphs
по-прежнему проверяет engine regression этапа3. Новый тест проверяет popup/widget
и rendered text surface, не читает private QTextDocument и не проверяет физическую
клавишу устройства. Само наличие4 строк в data-driven тесте ещё не означает PASS:
итог нового CI будет указан ниже.

### Сопоставление конкретных блоков с upstream beta11 (статический срез)

| Блок | Что уже есть upstream / что добавляет форк | Решение сейчас и граница доказательства |
|---|---|---|
| reader_source.cpp: raw FB2 path | Upstream EPUB container/spine не заменяет распознавание raw FictionBook, binary resources и FB2 cache identity | Keep; coverage fb2-engine, ресурсы и повторный EPUB/FB2. Не распространять EPUB archive gate на raw FB2 |
| reader_alignment.cpp::preserve + fb2::preserveAlignment | Сохранены upstream numeric IDs, style/class/role exclusions; форк добавляет FB2 title/epigraph/poem/stanza/v/text-author/date и notes/comments body | Не удалять семантические исключения как «дубликаты h1». Нужен paired EPUB/FB2 fixture до любого сужения |
| reader_beautifier.cpp::special + fb2::preserveBeautifier | Upstream special HTML blocks/classes сохранены; FB2 tags и emphasis/strikethrough дополняют их | Keep pending paired semantic tests. Helper сейчас проверяет имена DOM без отдельного format argument: cross-format влияние проверять fixture, а не обещать изоляцию по имени функции |
| reader_fb2.cpp::bindLanguage | Метаданные языка привязаны к FictionBook, explicit source lang имеет приоритет; это не настройка publisher font | Keep: важен язык переносов/selection при одновременном appearance preview. Нет основания удалять из-за новой page map |
| reader_fb2.cpp::markNumericNoteTitles | Маркируются только короткие числовые title внутри notes/comments | Keep: не заменяет canonical inpage_footnotes и не является вторым переключателем сносок |
| reader_comics.cpp::comicPageLayout / CSS | Mode меняет columns/margins и image layout; это не generic IllustrationProbe | Keep: upstream probe не эквивалентен пользовательскому comics mode; проверять off→on→off на FB2 и EPUB |
| reader_comics.cpp::singleComicPages | Читает EPUB OPF rendition:page-spread-center, bounded metadata | Это EPUB-specific ветка внутри общего comics кода; не переносить ожидание OPF на FB2 и не удалять из-за отсутствия spine у FB2 |
| reader_source.cpp: FB2 prefix/full и preview | FB2 whole-document/semantic ancestor handling отличается от EPUB spine windows | Keep до отдельного эквивалентного upstream механизма. Существующие Hybrid/prefix и comics preview проверки остаются; новый popup test не заменяет их |
| reader_session.cpp: общий async/frame/request | В этой области большая доля upstream generic flow; source positions, fraction и prepared preview используются обоими форматами | Не классифицировать целый файл как «FB2 patch». Удаление каждого guard требует отдельного воспроизводимого сравнения |

Это не blanket аудит всех hunks и не доказательство, что лишних изменений нет.
На этом срезе не найден безопасный кандидат на удаление с доказанным upstream
эквивалентом. Следующий узкий участок — paired semantic fixtures для alignment /
beautifier (особенно одинаковые DOM names в EPUB) и измеримый эквивалент preview/
Hybrid guards. Не меняем accepted FB2 runtime на основании одной гипотезы.

### Результат этапа4

[CI46425564914 PASS](https://github.com/Mutaracha/kobalt_ru/actions/runs/46425564914),
сборочный commit `d5a5afd7d29f2f184790f4dd7d9b4522b9f69f88`.
Linux scoped regressions включают PASS `russianSearchScopeCopy` и все4 data rows
`fb2NotePopupRoundTrip`, прежний engine и cross-format наборы оставлены включёнными.
Qt5 compile/refresh + package validation, audit и OTA safety также PASS.
Это Qt UI simulation, не аппаратная проверка экрана и клавиш Kobo и не полный
прогон всех upstream CTest suites.

Первый прогон нового UI fixture ошибочно записал неидентифицированный legacy JSON
без поля book; `readBookState` правильно отверг такую запись. Fixture исправлен
на production `writeBookState` с identity/schema и read-back assertion. Продуктовый
код storage и nonlinear не менялся; это не обнаруженный дефект FB2 и не повод
ослаблять проверку принадлежности book record.

- [Малый пакет с исправлением поиска](https://github.com/Mutaracha/kobalt_ru/actions/runs/46425564914/artifacts/15382550410), около7MB; внутренний ZIP сохраняет .adds пути.
- [Полный Qt5 пакет](https://github.com/Mutaracha/kobalt_ru/actions/runs/46425564914/artifacts/15382505382).

Runtime изменение этапа4 — только4 RU значения поиска; шрифты и bootstrap не
менялись. Малый пакет подходит поверх установленного NV Sable кандидата с теми
же ресурсами; для первого старого KF Sable кандидата нужен полный. Новая проверка
устройства ещё не подтверждена. Статический срез blocks выше остаётся частичным:
парные EPUB/FB2 semantic fixtures alignment/beautifier — следующий участок.

## Этап 5: парные semantic fixtures для alignment / beautifier

Пользователь подтвердил перевод поиска. Его device acceptance относится к
переводу; не расширяем подтверждение на всю матрицу FB2/EPUB.

Добавлен `engine.format-semantics` с настоящими отдельными FB2 и EPUB документами,
не сравнением только расширений и не подстановкой EPUB XML под FB2. Проверяются
DOM markers после обычного engine open: data-kobalt-prose, data-kobalt-paragraph,
data-kobalt-beautify. Probe существует только в test executable, использует уже
существующий test friend и не добавляет public API или изменений product helpers.

| Содержание | FB2 | EPUB counterpart | Проверка |
|---|---|---|---|
| Обычный длинный абзац | p | p | Разрешены alignment/paragraph/beautifier body markers |
| Обычный абзац с выделением | p + emphasis | p + em | Inline formatting не делает весь абзац неприменимым к нормализации |
| Заголовок | title/p | div.chapter-title/p | Нет обычных paragraph/beautifier/alignment markers |
| Эпиграф | epigraph/p | div.epigraph/p | Нет paragraph/beautifier markers; alignment policies различаются осознанно |
| Стихи | poem/stanza/v | div.poem/p | Нет paragraph/beautifier markers; FB2 verse также исключён из ordinary alignment |

Важная граница: EPUB semantic classes в текущем generic classifier ограничивают
paragraph spacing, но не обязательно выравнивание. FB2 semantic elements имеют
более строгий preserveAlignment. Тест **не требует одинаковых пикселей или всех
одинаковых настроек у разных форматов**: базовые stylesheets различаются.

Для каждого документа сохраняются text, XPointers и classification markers.
Затем последовательно применяются left/right/justify и три beautifier flags,
проверяются неизменность source anchors/text/markers и готовность кадра; возврат
к publisher alignment и выключенным beautifier flags должен восстановить исходный
кадр того же документа. Маркеры не означают, что визуальная разница гарантирована
для любой книги: это проверка eligibility, а не обещание нового оформления.

В Linux scoped workflow также добавлены существующие `engine.alignment` и
`engine.beautifier` (раньше в этом beta11 workflow они отдельно не запускались).
Старые note/preview/cache/session проверки не отключаются. Новый набор прошёл CI (см. результат ниже).

Это парная regression текущего форка, **не полный upstream-vs-fork differential
run**. Сопоставление с upstream source остаётся статическим. Результат не даёт
оснований удалить все FB2 guards или объявить любые EPUB документы неизменными.
На этапе5 production код и перевод не менялись; новая установка пользователю
для самих этих тестов не требуется.

### Результат этапа 5

- Commit `f8ee6b465d77e6d86c2b15eec7012138e5914d52`,
  [CI 46433937676](https://github.com/Mutaracha/kobalt_ru/actions/runs/46433937676):
  **все четыре jobs PASS**, включая Linux paired semantic test, upstream alignment /
  beautifier suites и полный Qt5 build. Локальные Python unit tests: **13 PASS**.
- Первый запуск `46432979068` выявил compile error нового probe: у `ldomNode` нет
  `getXPointer()`. Исправлено на штатный `ldomXPointer(node, 0)`. Это ошибка теста,
  а не регрессия ридера; production код не менялся.
- Парные fixtures подтвердили описанную eligibility policy, неизменность текста /
  source anchors и обратимость настроек в пределах каждого формата. Различие
  FB2/EPUB semantic alignment не требует автоматически вырезать FB2 preserve helpers.
  Безопасно избыточных production hunks этим этапом не обнаружено и не удалено.
- Проверка на физическом устройстве этим CI не заменяется. Нет полного corpus
  differential upstream-vs-fork прогона; такой вывод из этих fixtures делать нельзя.

Пакеты того же успешного запуска (GitHub может запросить вход):
[полный NV Sable Qt5](https://github.com/Mutaracha/kobalt_ru/actions/runs/46433937676/artifacts/15386897317)
и [малый reader update](https://github.com/Mutaracha/kobalt_ru/actions/runs/46433937676/artifacts/15387052263).
Малый вложенный ZIP сохраняет пути полного пакета и распаковывается с корня с
объединением каталогов; нужны уже установленные совместимые NV Sable ресурсы.
Новый пакет ради одного этапа5 не обязателен: изменения этапа — только тесты и CI.

## Уточнение: Hybrid FB2 и упаковка provenance

`series-provenance.json` теперь предназначен только для внешних build artifacts:
рядом с полным ZIP и с малым ZIP. Во вложенных устанавливаемых ZIP его нет;
на устройство он не копируется. Старый уже установленный файл обновление не удаляет.
Это уточнение заменяет прежнее описание малого overlay из четырёх файлов: остаются
три файла — reader library, manifest и version с прежними путями.

Проверка исходников Hybrid: в `reader_source.cpp` FB2 startup candidate требует
chapterMode, cache miss, отсутствия сохранённой позиции и явного spine window,
разрешённого KOBALT_FB2_HYBRID и достаточного объёма текста. Проверки
`!inpageFootnotes_` здесь нет. Тот же candidate уже присутствовал в принятой beta10
серии `65d656cb`, поэтому это **не новое снятие ограничения в beta11**.

Beta11 сохраняет upstream `pageNoteLayout()` / WholeBook fallback для частичных
spine windows и включённых нижних сносок. Поэтому «любые сноски теперь не имеют
ограничений» — слишком широкое утверждение. Корректность popup/navigation из этапа4
также не является benchmark ускоренного открытия FB2 со сносками.

В beta11 есть upstream изменения общего пути (например, разбор spine XPointer без
регулярного выражения и расширение окна через длинные серии пустых spine items),
но их нельзя объявлять новым ускорением native FB2 prefix. Измерений beta10 vs beta11
на тех же FB2/устройстве/настройках пока нет. Секционная загрузка FB2 и ускоренное
открытие сохранённой середины этим переносом не реализованы.

## Повторно открытая проверка: Hybrid pagination со сносками

Пользователь сообщил расхождение на главе 9 тестовой книги. Пока не уточнены
конкретная книга, пара сравниваемых режимов, значения и настройки, это device
report, а не локализованный дефект. Корректность Hybrid-счётчика со сносками
**не считаем принятой** по прежним зелёным UI/semantic тестам.

Commit `f0b8264a` усиливает тест, но ещё не является результатом проверки:
- прежний prefixNotesAndBodyImages больше не может молча пройти через full fallback;
- новый strict gate требует реальный prefix в четырёх сочетаниях нижних сносок /
  hide_nonlinear_fragments;
- синтетическая FB2: 12 глав, повторные ссылки и длинная сноска в отдельном body;
- сравниваются внутренние страницы prefix с Accurate, отсутствие окончательного
  total до фона, total после фона, позиция при adoption и все синтетические страницы;
- Linux CI также получает обе реальные книги из сохранённого FB2-034 архива:
  сравнение итоговых totals и выборки кадров (шаг pages/24), не исчерпывающая
  проверка всех кадров реальных книг и не точное воспроизведение устройства.

Новые тесты ещё требуют компиляции/выполнения CI. При расхождении сначала
локализовать фазу prefix / background count / adoption / UI; не ослаблять проверку
ради зелёного статуса. Изменений production pagination пока нет.

Первый strict CI [46462521435](https://github.com/Mutaracha/kobalt_ru/actions/runs/46462521435)
**FAIL**: synthetic-12-chapters, notes=0, hide=0, prefix=1, partial=45,
Accurate=294; первое отличие кадра page=15. Это не воспроизведение пользовательской
главы9 и пока не локализованная production ошибка. В частности, `pages()` может
включать lookahead вне читаемой части prefix. Поэтому последующий тест
`b05bf74c` ограничивает сравнение полем `visiblePages_` через существующий test
friend, печатает границу READABLE и собирает PREFIX/ADOPTED diagnostics по матрице.
Результат этого уточнённого прогона пока неизвестен:
[46464055878](https://github.com/Mutaracha/kobalt_ru/actions/runs/46464055878).
Ни исходный FAIL, ни ожидающий прогон не считаются приёмкой; product code не менялся.

## Глава9: воспроизведение и исправление TOC boundary

Устройство: полный f8ee6b4; пользовательская диагностика `eb15d37`, книга1,
сноски on, дополнительные разделы видимы, Literata13pt/120%/justify/hyphenation on.
Одинаковый текст главы9 после TOC jump показывал chapter8/1 page left до
перелистывания; повторный TOC jump воспроизводил дефект в Hybrid и Accurate.

Автотест15964269 использует реальную книгу1, 54px, NV Literata и размер layout
1234x1547 из диагностики. Не имитирует точный hardware frame/chrome. Сначала
959ca36c воспроизвёл FAIL: [46657057401](https://github.com/Mutaracha/kobalt_ru/actions/runs/46657057401).
После исправления [46658616286](https://github.com/Mutaracha/kobalt_ru/actions/runs/46658616286):
- TOC targeted regression **PASS**, первый/повторный переход в Accurate и Hybrid:
  chapter9 сразу, chapter1/20 до и после перелистывания. Число20 относится к CI
  layout; это не обещание16 страниц для любого устройства/набора параметров.
- Qt5 build/package/refresh **PASS**.
- **Общий Linux job FAIL**: strict prefix frame parity, НЕ TOC regression.
  Остальные ctest после этого fail не выполнялись. Весь CI зелёным не объявлять.

Механизм: native FB2 TOC хранит `ldomXPointer(section, 0)`, тогда как переход по
экспортированному XPath раздела восстанавливает `(section, -1)`. Сравнение start
из cached chapter index с текущим anchor считало переход раньше начала собственной
главы. Теперь tocChapters строит page/index positions по тому же опубликованному
XPath, который использует навигация, с native pointer fallback только при
неразрешимом адресе. Не меняем XML, тексты, алгоритм пагинации или сохранённую
позицию ради исправления названия главы. Общий toc path затрагивает и EPUB;
расширенную EPUB-specific regression после исправления ещё не запускали.

Экспериментальные пакеты15964269 для отдельной проверки TOC fix (device unverified,
**НЕ закрывают strict Hybrid regression**):
[малый ZIP](https://github.com/Mutaracha/kobalt_ru/actions/runs/46658616286/artifacts/15494356218),
[полный NV Sable](https://github.com/Mutaracha/kobalt_ru/actions/runs/46658616286/artifacts/15494022621).
Содержимое ресурсов малого overlay должно соответствовать manifest; provenance
только во внешнем архиве, не внутри устанавливаемого ZIP.

### Долгое ожидание фонового расчёта — отдельно

В recorded episode native prefix готов22:02:37.417, visible_pages22/layout pages45.
Full document work стартует22:04:44.868 и готов22:04:49.813 (686 pages);
worker job длится5069ms. Временные метки приводятся из диагностики, не как benchmark.
Исходники session: `backgroundCountTurns=3`, счётчик включается после трёх turns
без изменения appearance; `requestMenuPagination()` также включает count при
pending state. До этого разрешена только cached-only попытка; после начала
действует quiet gate2000ms. Поэтому wall-clock ожидание не равно чистой пагинации.
Пока не доказано, какой именно trigger объясняет весь интервал конкретной записи.
Политику запуска в15964269 не меняли; немедленный full build без settled-reading
не следует вводить без проверки прерывания, preview и энергопотребления.

### Остаток — in progress

Strict synthetic test всё ещё показывает отличие prefix page15 (notes off/hide off)
внутри читаемой области. Это не прежняя гипотеза о сравнении только lookahead.
Полный отчёт по всей матрице пока обрезался лимитом отдельных GitHub notices;
следующий workflow собирает diagnostics в одно notice, сохраняя fail assertion.
Нужно локализовать причину до приёмки Hybrid-сносок. Рабочий код prefix не меняли.

## Публикация остатка главы после background full count

Пользователь подтвердил15964269: переходы по главам считают правильно. Условие
запуска после трёх перелистываний без изменения оформления **оставляем**, скорость
на другой книге устроила; изменение scheduler не требуется.

Новый report: `21db7e9`, приложены FB2 «Бойня номер пять» и diagnostics.zip.
После завершения Hybrid background count колонтитул показывал330 до конца книги
вместо остатка главы; следующий turn исправлял отображение. Диагностика включает
full-document-ready333 pages. Конечный state.json относится уже к другой книге;
его нельзя выдавать за снимок ошибочного330. Пользовательские входы сохранены
в исходном коммите/каталоге без изменения байтов.

### Механизм и исправление

`chapterPageCount()` возвращал default SpineItem при windowFirst_<0 — это верно
для обычного whole document, но не для native FB2 prefix, у которого тоже нет
EPUB spine window. UI reader_settings в отсутствие Pending/Exact использовал
rough_item_pages; для FB2 rough item в готовом full layout означает всю книгу.
Таким образом, во время публикации счётчика брался whole-book extent вместо
chapter extent. На следующем turn full document принимался и chapterProgress
давал правильное значение.

Runtime b9fc057e пропускает native FB2 prefix к уже существующему full-document
chapter query: Pending до готовности full, Exact по source anchor после неё.
EPUB guards сохранены, scheduler/три turns/quiet gate не менялись.

### Проверки и ограничения

- Тест bc2d2d3c на приложенной книге до fix: CI46675967444 FAIL, pending=0
  вместо Pending. Это проверка отсутствовавшего состояния, не screenshot replay330.
- Fix b9fc057e: CI46677460369 дошёл до правильного Pending/Exact, но дополнительная
  проверка adoption на исходной lazy opening position без turns дала FAIL.
  Этот отдельный edge case не считается исправленным.
- Уточнённый пользовательский сценарий f74940eb явно переходит на страницу после
  трёх turns перед background build. [CI46678864875](https://github.com/Mutaracha/kobalt_ru/actions/runs/46678864875):
  **PUBLICATION PASS**, Pending перед count, Exact совпадает с независимо открытым
  Accurate, position/chapter count сохраняются при adoption без ещё одного turn.
  В CI settings: Front matter4/4, book463. Это не hardware pagination333 и не
  обещание одинаковых абсолютных чисел при другом layout.
- TOC chapter9 first/repeated jumps Accurate/Hybrid **PASS**, Qt5 build/package
  **PASS**, локальные Python tests14 **PASS**, полный export серии успешен.
- Общий Linux job всё ещё **FAIL** из-за отдельного strict prefix image parity;
  ctest suites после этого assert не выполнялись. UI/device acceptance новой
  publication-правки пока нет. Не объявлять весь CI зелёным.

Экспериментальные пакеты f74940eb с runtime publication fix b9fc057e:
[малый reader update](https://github.com/Mutaracha/kobalt_ru/actions/runs/46678864875/artifacts/15504642701),
[полный NV Sable](https://github.com/Mutaracha/kobalt_ru/actions/runs/46678864875/artifacts/15504532850).
Малый overlay сохраняет пути; совместимые resources обязательны по manifest.
Проверить: при неизменном оформлении перелистнуть3 раза, дождаться count и
сверить именно поле «до конца главы» ДО следующего turn. Не менять scheduler.
Открыты strict prefix parity и lazy-start adoption edge case; эти пакеты их
исправлением не являются.


## Superseding: отдельный функциональный аудит Hybrid FB2

[Отдельный отчёт](beta11-fb2-hybrid-audit.md) содержит полный реестр функций,
механизмы исправлений, ограничения и device checklist. Runtime061a46c7,
[CI46698908830](https://github.com/Mutaracha/kobalt_ru/actions/runs/46698908830):
**все4 jobs PASS**, включая ранее падавшие strict prefix кадры и lazy-anchor
adoption, публикацию счётчика до перелистывания, words/ranges, source search,
TOC9 и выбранные EPUB differential scenarios. Прежние FAIL выше — история,
а не текущий результат; проверки не отключались.

Пользователь подтвердил TOC15964269 и оставил запуск после3 turns; новых изменений
scheduler нет. Приёмка новых runtime изменений на устройстве ещё требуется.
Пакеты и отдельные непроверенные сочетания перечислены в новом отчёте.

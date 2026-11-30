# Beta11: применимость доработок FB2/comics относительно EPUB

## Статус и рамки

Первичный статический аудит экспортированной beta11 серии. Это не завершённая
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
| Скрытие nonlinear fragments | EPUB spine может содержать linear=no | FB2 не имеет EPUB spine | Кандидат на недоступность для FB2; проверить отдельно FB2 notes sections, это не EPUB nonlinear spine |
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
2. Проверить gating nonlinear и embedded-font UI по возможностям документа.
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

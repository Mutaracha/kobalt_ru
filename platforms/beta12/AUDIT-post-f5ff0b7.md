# Аудит доработок после f5ff0b71

Анализ 18 коммитов от `f5ff0b71` до `f995eb99`. Каждый коммит рассмотрен с точки
зрения: **почему проблема не была обнаружена при подготовке патчей**, **реальная
необходимость исправления**, и **является ли изменение новым (отсутствует в апстрим)**.

---

## Сводка по категориям

| Категория | Коммитов | Описание |
|-----------|----------|----------|
| A. Утерянные hunk'и при регруппировке | 6 | 29 beta.11 патчей → 7 beta.12; при слиянии потеряны объявления и includes |
| B. Изменения API beta.12 upstream | 4 | upstream изменил сигнатуры функций, структуру CMake, добавил валидацию |
| C. Преэкзистирующие баги форка | 3 | существовали в beta.11, маскировались другой средой сборки |
| D. Новые баги, введённые при работе | 3 | ошибки копирования/редактирования при портировании |
| E. CI инфраструктура | 2 | создание и отладка нового workflow |

---

## Категория A: Утерянные hunk'и при регруппировке (29 → 7 патчей)

Beta.11 содержала 29 патчей. При рефакторинге в 7 beta.12 патчей несколько
beta.11-патчей сливались в один. При слиянии **физически потерялись** hunk'и,
которые добавляли объявления членов класса и include-директивы.

### A1. `76816ef8` — ColumnView comics member declarations

**Что:** патч 020 использует `comicStarts`, `comicInternalPages`, `comicCenters`,
`comicImages`, `comicVerticalOffsets`, `comicImageRects`, `firstPage()`,
`comicOffset()` — но они не объявлены в private-секции `ColumnView`.

**Почему не было сделано при подготовке:** beta.11 патч `020-fb2-engine-core`
содержал hunk `@@ -330,6 +388,19 @@ private:` с объявлениями всех этих
членов и методов. При регруппировке в beta.12 этот hunk **был физически
утерян** — beta.12 патч содержит методы, использующие эти члены, но не
содержит их объявлений.

**Реальная необходимость:** да, без объявлений код не компилируется (11 ошибок).
**Новая зависимость:** нет — это восстановление утраченного кода из beta.11.

### A2. `162548fa` — ToolbarComposition darkTheme/comics members

**Что:** `fork_reader_actions.cpp` обращается к `toolbarComposition.comics` и
`toolbarComposition.darkTheme`, но в `ToolbarComposition` этих членов нет.

**Почему не было сделано при подготовке:** beta.11 патч `030-reader-ui`
содержал hunk `@@ -31,11 +31,13 @@ struct ToolbarComposition` с добавлением
`QPushButton *darkTheme = nullptr, *comics = nullptr;`. При регруппировке
этот hunk был утерян. Beta.12 патч добавил `darkTheme`/`comics` в private-секцию
класса `Navigation`, но не в `ToolbarComposition` — это два разных типа.

**Реальная необходимость:** да, без этого 2 ошибки компиляции.
**Новая зависимость:** нет — восстановление утраченного кода.

### A3. `1c915459` — locale_font_roles.h include в 3 файлах

**Что:** `appearance_settings.cpp`, `style_illustrations.cpp`, `sleep_designs.cpp`
используют `localeDefaultFontFace()` и `localeReadingFamily()` из
`reading/locale_font_roles.h`, но не включают заголовок.

**Почему не было сделано при подготовке:** в beta.11 includes добавлялись в
**разных патчах**: `030-reader-ui` добавлял include в одни файлы, а
`040-reader-controls-settings` и `050-presentation` — в другие. При слиянии
этих трёх патчей в один beta.12 `030-reader-ui`, include-директивы из
`040` и `050` **не были перенесены**.

**Реальная необходимость:** да, 8 ошибок компиляции.
**Новая зависимость:** нет — восстановление утраченных includes.

### A4. `89d33731` — locale_text.h include в activity_charts.cpp

**Что:** `activity_charts.cpp` использует `ui::statisticFont()` из
`ui/style/locale_text.h`, но не включает заголовок.

**Почему не было сделано при подготовке:** beta.11 патч `050-presentation`
добавлял `#include "ui/style/locale_text.h"` в `activity_charts.cpp`.
При слиянии в beta.12 `030` этот include был утерян.

**Реальная необходимость:** да, 1 ошибка компиляции.
**Новая зависимость:** нет.

### A5. `d87b791e` — sleep_letter_text.h include в sleep_designs.cpp

**Что:** `sleep_designs.cpp` использует `sleeptext::fill()` из
`sleep_letter_text.h`, но не включает заголовок.

**Почему не было сделано при подготовке:** beta.11 патч `050-presentation`
добавлял `#include "sleep_letter_text.h"` в `sleep_designs.cpp`. При слиянии
в beta.12 `030` этот include был утерян.

**Реальная необходимость:** да, 1 ошибка компиляции.
**Новая зависимость:** нет.

### A6. `6712b629` — return_title_text.h + QScopedValueRollback в reader_build.cpp

**Что:** `reader_build.cpp` использует `ui::returnTitleSizeHint()` и
`QScopedValueRollback<bool>` без include.

**Почему не было сделано при подготовке:** beta.11 патчи `030-reader-ui` и
`040-reader-controls-settings` оба добавляли эти includes. При слиянии они
были утеряны.

**Реальная необходимость:** да, 2 ошибки компиляции.
**Новая зависимость:** нет — `QScopedValueRollback` это QtCore, не новая
зависимость. `return_title_text.h` — fork-заголовок из beta.11.

---

## Категория B: Изменения API beta.12 upstream

Upstream beta.12 внёс структурные изменения, которые сделали fork-код
несовместимым. Эти проблемы **не могли быть обнаружены** по опыту beta.11.

### B1. `c14b6c37` — paintSleepBattery: Battery → QRect

**Что:** fork вызывает `paintSleepBattery(painter, battery, ...)`, передавая
`Battery` struct, но beta.12 upstream изменил сигнатуру на
`paintSleepBattery(painter, const QRect &labelArea, const QString &label, ...)`.

**Почему не было сделано при подготовке:** в beta.11 upstream
`paintSleepBattery` принимал `const Battery &` — fork-код был корректен.
Beta.12 **переименовал** старую функцию в `paintTileBattery` и ввёл новую
`paintSleepBattery` с другой сигнатурой. Это изменение API upstream,
которое не было учтено при портировании.

**Реальная необходимость:** да, 1 ошибка компиляции (type mismatch).
**Новая зависимость:** нет — используется существующая upstream функция
с обновлённой сигнатурой.

### B2. `5b933bb5` — регистрация новых .cpp в CMakeLists

**Что:** 4 новых файла (`publication_fb2.cpp`, `fb2_binary_document.cpp`,
`fb2_binary_index.cpp`, `fb2_resources.cpp`) и 2 (`debug_language.cpp`,
`locale.cpp`) не зарегистрированы в CMakeLists.txt.

**Почему не было сделано при подготовке:** beta.11 upstream **не имел**
`src/publication/CMakeLists.txt` и `src/support/CMakeLists.txt` — структура
сборки была совершенно иной (использовались другие CMakeLists). Beta.12
**реструктурировал** систему сборки, добавив per-directory CMakeLists с
явными списками файлов. Fork-файлы, которые автоматически подхватывались
в beta.11, теперь требуют явной регистрации.

**Реальная необходимость:** да, linker error (undefined reference).
**Новая зависимость:** нет — регистрируются fork-файлы в upstream CMakeLists.
`src/app` и `src/engine` используют GLOB и не требуют изменений.

### B3. `f995eb99` — relative includes в src/support/

**Что:** `debug_language.cpp`, `locale.cpp`, `locale.h` используют
`#include "support/main_thread.h"` вместо `#include "main_thread.h"`.

**Почему не было сделано при подготовке:** beta.11 upstream не имел
`src/support/CMakeLists.txt`. В beta.11 сборка support-кода шла через другой
CMakeLists, который добавлял `-iquote src/` в include path — префикс
`support/` работал. Beta.12 ввёл `src/support/CMakeLists.txt` без `-iquote src/`,
и существующие файлы (`diagnostics.cpp`) используют относительные includes.

**Реальная необходимость:** да, fatal error (No such file or directory).
**Новая зависимость:** нет — префикс `support/` несовместим с beta.12
build target configuration. Другие файлы в той же директории уже используют
relative includes.

### B4. `de761e07` — string parity (en == ru keys)

**Что:** beta.12 CMake добавил `kobalt_check_string_parity` — валидацию,
требующую точного совпадения ключей между en.strings и ru.strings.

**Почему не было сделано при подготовке:** beta.11 upstream **не имел**
проверки parity (0 упоминаний `kobalt_check_string_parity`). Это новая
валидация в beta.12 `cmake/strings.cmake`. Fork-ключи, добавленные только
в ru.strings, никогда не проверялись на соответствие en.strings.

**Реальная необходимость:** да, CMake configure error.
**Новая зависимость:** нет — 56 en.strings ключей и 3 ru.strings ключа
добавлены для fork-функционала, уже существующего в коде. 0 ключей удалено
или переименовано относительно upstream.

---

## Категория C: Преэкзистирующие баги форка

Эти баги существовали в beta.11 патчах, но **маскировались** средой beta.11
(другие пути файлов, другая структура классов, отсутствие parity check).

### C1. `75b92d76` — readToken → powerBookToken

**Что:** fork вызывает `readToken(database, identity)` — ни `readToken`,
ни `database` не определены нигде. Правильный вызов: `powerBookToken(volume, identity)`.

**Почему не было сделано при подготовке:** этот код **идентичен** в beta.11
патче. В beta.11 файл `home_sleep_screen.cpp` находился в
`platforms/kobo/common/` — другой путь, который мог не компилироваться в
beta.11 qt5 build. В beta.12 upstream переместил файл в
`src/hosts/kobo/common/`, который включается в qt5 build.

**Реальная необходимость:** да, 2 ошибки компиляции.
**Новая зависимость:** нет — `powerBookToken` уже определён в fork-коде
(`last_read_book.h`), используется в трёх других местах того же файла.

### C2. `6902d389` — локальная переменная settings в syncAppearancePreview

**Что:** `syncAppearancePreview()` использует `settings->requestedAppearance()`
без объявления локальной переменной `settings`.

**Почему не было сделано при подготовке:** этот код **идентичен** в beta.11
патче. В beta.11 upstream структура `PreparedControls` не существовала
(0 упоминаний), и `settings` был доступен как член класса Reader напрямую.
Beta.12 ввёл `PreparedControls` и переместил `settings` внутрь неё. Fork-код,
ссылающийся на `settings` напрямую, перестал компилироваться. Функция
`syncAppearanceControls()` в том же файле правильно объявляет
`auto *settings = appearanceEdit.current()` — фикс повторяет этот паттерн.

**Реальная необходимость:** да, 1 ошибка компиляции.
**Новая зависимость:** нет — `appearanceEdit.current()` уже используется
в соседней функции.

### C3. `835ad6f6` — \u2014 escape → literal em-dash

**Что:** en.strings использует `\u2014` (unicode escape), но beta.12
`cmake/strings.cmake` принимает только `\["\\nrt]` escape sequences.

**Почему не было сделано при подготовке:** beta.11 не имел `strings.cmake`
regex-валидации. `kosync.learn_more_description` с `\u2014` был добавлен в
en.strings при работе над beta.12 (26 ключей добавлены в патч 030). Upstream
en.strings использует literal `—` (U+2014), а не escape.

**Реальная необходимость:** да, CMake configure error.
**Новая зависимость:** нет — literal `—` соответствует upstream паттерну.

---

## Категория D: Новые баги, введённые при работе над beta.12

### D1. `115203ef` — дубликат words.show_list в ru.strings

**Что:** ключ `words.show_list` добавлен дважды в ru.strings (строка 19010
в алфавитной позиции и строка 19362 как блуждающая строка в конце файла).

**Почему не было сделано при подготовке:** beta.11 патч имел `words.show_list`
один раз. Дубликат был введён при ручном добавлении missing-ключей в процессе
фиксации parity — строка была случайно добавлена в конец файла вместо
алфавитной позиции, где уже существовала правильная копия.

**Реальная необходимость:** да, CMake configure error (Duplicate key).
**Новая зависимость:** нет.

### D2. `c729d227` — дубликат evictDocumentCache parameter line

**Что:** в `reader_session.h` строка
`const QString &bookPath = {}, const QByteArray &fingerprint = {});`
повторяется дважды.

**Почему не было сделано при подготовке:** beta.11 патч `050` имел эту строку
один раз. При регруппировке beta.12 патч был пересобран, и строка была
случайно продублирована (copy-paste ошибка при редактировании hunk).

**Реальная необходимость:** да, 2 ошибки компиляции (syntax error).
**Новая зависимость:** нет.

### D3. `e922e181` — include path в fork_text_preset_names.h

**Что:** `#include "text_presets.h"` вместо `#include "settings/text_presets.h"`.

**Почему не было сделано при подготовке:** beta.11 патч имел тот же
`#include "text_presets.h"` — но в beta.11 build system include path был
другим. Это тот же класс проблемы, что и B3 (изменение build системы
в beta.12), но проявляется как include path, а не как relative include.
Файл находится в `src/reading/`, а `text_presets.h` — в `src/settings/`.

**Реальная необходимость:** да, fatal error.
**Новая зависимость:** нет — `settings/text_presets.h` соответствует
`-iquote src/` include path, используемому beta.12 build.

---

## Категория E: CI инфраструктура

### E1. `f5ff0b71` — beta12-build.yml workflow

**Что:** новый workflow для компиляции Qt5 device package через Docker.

**Реальная необходимость:** да — beta.11 CI компилировал fork, но beta.12
не имела build workflow. Audit gate (`beta12.yml`) проверяет только
применимость патчей, не компиляцию.
**Новая зависимость:** нет — workflow использует существующие upstream
CMake presets и Docker SDK image.

### E2. `56adfacc` — KOBALT_CONTAINER_BUILD_ORIGIN=other

**Что:** Docker контейнеру передаётся `KOBALT_CONTAINER_BUILD_ORIGIN=other`.

**Почему не было сделано при подготовке:** beta.12 `cmake/build-config.cmake`
проверяет наличие `.env` файла, если `GITHUB_ACTIONS` не установлен и
`KOBALT_CONTAINER_BUILD_ORIGIN` не задан. Docker контейнер не наследует
`GITHUB_ACTIONS=true`. Это новое требование beta.12, отсутствующее в beta.11.

**Реальная необходимость:** да — без этого CMake configure падает.
**Новая зависимость:** нет — переменная окружения, не кодовая зависимость.

### E3. `34b9a66f` — upload build log artifact

**Что:** при ошибке сборки лог загружается как artifact.

**Реальная необходимость:** нет (отладочный инструмент). Добавлен потому,
что GitHub Actions log API недоступен из sandbox (Azure blob storage endpoint
не в списке разрешённых хостов). Позволяет получать ошибки через artifacts API.
**Новая зависимость:** нет.

---

## Итоговая таблица

| Коммит | Категория | Преэкзистирует в beta.11? | Реальная необходимость? | Новая зависимость? |
|--------|-----------|---------------------------|------------------------|-------------------|
| `76816ef8` ColumnView members | A: утерян hunk | да (был в beta.11 020) | да | нет |
| `162548fa` ToolbarComposition | A: утерян hunk | да (был в beta.11 030) | да | нет |
| `1c915459` locale_font_roles.h | A: утерян include | да (в 040+050) | да | нет |
| `89d33731` locale_text.h | A: утерян include | да (в 050) | да | нет |
| `d87b791e` sleep_letter_text.h | A: утерян include | да (в 050) | да | нет |
| `6712b629` return_title+QScoped | A: утерян include | да (в 030+040) | да | нет |
| `c14b6c37` paintSleepBattery | B: API change | код да, ошибка нет | да | нет |
| `5b933bb5` CMakeLists register | B: build restructure | нет (не нужно было) | да | нет |
| `f995eb99` relative includes | B: build restructure | код да, ошибка нет | да | нет |
| `de761e07` string parity | B: new validation | нет (no parity check) | да | нет |
| `75b92d76` readToken | C: masked bug | да (идентичен) | да | нет |
| `6902d389` settings var | C: masked bug | да (идентичен) | да | нет |
| `835ad6f6` \u2014 escape | C: masked bug | нет (новый ключ) | да | нет |
| `115203ef` words.show_list dup | D: new bug | нет (введён при parity fix) | да | нет |
| `c729d227` evictDocCache dup | D: new bug | нет (введён при regroup) | да | нет |
| `e922e181` text_presets.h path | B+D: build+path | код да, ошибка нет | да | нет |
| `f5ff0b71` beta12-build.yml | E: CI infra | нет (новый workflow) | да | нет |
| `56adfacc` BUILD_ORIGIN | E: CI infra | нет (новое требование) | да | нет |
| `34b9a66f` log artifact | E: CI infra | нет (debug tool) | нет | нет |

**Вывод:** ни один коммит не добавляет зависимостей, отсутствующих в upstream.
Все исправления — это либо восстановление утраченного при регруппировке кода
(категория A, 6 коммитов), либо адаптация к изменениям API beta.12 upstream
(категория B, 4 коммита), либо исправление преэкзистирующих багов (категория C,
3 коммита), либо исправление новых ошибок, введённых при портировании
(категория D, 3 коммита).

**Корневая причина большинства проблем (A, 6 из 18):** механическое слияние
29 beta.11 патчей в 7 beta.12 без проверки, что все hunk'и (особенно include-
директивы и member declarations) перенесены. Beta.11 CI компилировал код
и эти hunk'и присутствовали — но при регруппировке они были утеряны, а audit
gate (`beta12.yml`) проверяет только применимость патчей, не компиляцию.

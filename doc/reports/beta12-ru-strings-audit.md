# Аудит русского перевода beta12 против английского исходника

**Статус: предложение, к переводу ничего не применено.** Форк-правило —
переводы идут по approval workflow ([план](../../FB2_FORK_PLAN.md), «Отложенные
расширения»); этот документ даёт сравнение и готовые формулировки, а правка
патча 010 делается только после подтверждения списка.

**Зачем.** Обратная связь по скриншотам beta12 (`external/reports/22e866e/scr.zip`,
117 снимков настроек): заголовок «Мелкие настройки» и часть описаний выглядят
урезанными относительно английского исходника. Проверка показала три разных
причины, которые не видит существующий CI-гейт: гейт
(`cmake/strings.cmake`, `kobalt_check_string_parity`) сверяет только набор
ключей, а не смысл текста.

## Что сравнивалось

| Артефакт | Источник |
|---|---|
| Английский исходник beta12 | `assets/en.strings` из закреплённого апстрима `288a2bdb…` (`upstream.lock.json`, профиль `beta12`) |
| Русский оверлей beta12 | `assets/ru.strings` из патча `platforms/beta12/patches/010-ru-localization.patch` |
| Английский beta11 | `assets/en.strings` апстрима `9f74370…` |
| Русский beta11 | `assets/ru.strings` из `platforms/beta11/patches/010-ru-localization.patch` |
| Согласованный текст ревью | [beta12-strings-translation.md](beta12-strings-translation.md) |
| Визуальная сверка | `external/reports/22e866e/scr.zip` — 117 снимков экранов настроек beta12 |

Команда (повторяемая, ничего не меняет на диске):

```bash
python3 scripts/prepare_source.py --version beta12          # build/source-beta12/assets/en.strings
python3 doc/tools/strings-audit.py \
    --en build/source-beta12/assets/en.strings \
    --ru platforms/beta12/patches/010-ru-localization.patch \
    --en-previous <beta11>/assets/en.strings \
    --ru-previous platforms/beta11/patches/010-ru-localization.patch \
    --review doc/reports/beta12-strings-translation.md
```

## Итог

| Категория | Количество | Что значит |
|---|---|---|
| `missing` | 0 | ключей без перевода нет — гейт паритета проходит |
| `stale (substantive)` | 23 | английский текст изменился в beta12, перевод остался прежним → **неверное описание** |
| `stale (cosmetic)` | 40 | изменились только `...`→`…`, апострофы и заглавные — перевод не нужен |
| `short` | 8 | русская строка заметно короче английской или потеряла предложение |
| `abbreviated` | 27 | применён текст короче согласованного в ревью более чем на 8 символов |
| `orphan (dead)` | 26 | ключ удалён из апстрима, перевод остался мёртвым |
| `fork_only` | 29 | форк-ключи (плюральные формы, язык интерфейса, комиксы) — норма |

Главный вывод: описания «урезаны» не из-за длины перевода, а из-за двух
процессов — часть строк сократили при применении относительно согласованного
текста ревью (27), часть осталась от beta11 после переписывания английского
текста (23). Оба класса чинятся в одном патче 010.

## 1. Терминология настроек (то, что видно пользователю)

| Ключ | Сейчас | Английский | Предложение |
|---|---|---|---|
| `settings.section_nitpicks` | Мелкие настройки | Nitpicks | **Тонкая настройка** |
| `settings.defaults` (вкладка) | Стандартные | Defaults | **По умолчанию** |
| `settings.section_power` | Энергосбережение | Power Management | **Управление питанием** |
| `settings.section_power_savings` | Энергосбережение | Power Savings | **Экономия энергии** |

- «Мелкие настройки» звучит пренебрежительно и не описывает содержимое
  раздела (прогресс, номера страниц, запуск, типографика). Альтернативы:
  «Тонкая настройка» (рекомендуется), «Детали», «Прочее».
- `settings.section_power` и `settings.section_power_savings` сейчас —
  одна и та же русская строка при разных английских заголовках.
- «Стандартные» как подпись вкладки — прилагательное без существительного;
  «По умолчанию» совпадает с языком остальных пунктов.

## 2. Устаревшие описания (23) — английский изменился, перевод нет

Формулировки ниже местами обещают то, чего в beta12 больше нет
(«Применяется ко всем книгам», «настройка яркости Android»), поэтому это
не стилистика, а неверная информация.

| Ключ | Английский (beta12) | Сейчас RU | Предлагается RU |
|---|---|---|---|
| `annotations.export_compression` | Exports are saved as ZIP files. Unzip the archive to open the Markdown or HTML file. | Экспорт сохраняется в ZIP. Распакуйте архив, чтобы открыть Markdown или HTML. | Экспорт сохраняется в виде ZIP-архива. Распакуйте его, чтобы открыть файл Markdown или HTML. |
| `library.resource_folders_description` | Choose folders for dictionaries, fonts and custom icons. Changes take effect the next time you open a book. | Выберите папки словарей, шрифтов и своих значков. Изменения загрузятся при следующем открытии книги. | Выберите папки для словарей, шрифтов и своих значков. Изменения вступят в силу при следующем открытии книги. |
| `light_panel.system_brightness_description` | Use system brightness setting. Manual adjustments are remembered for reading. | Использовать настройку яркости Android. Ручные изменения запоминаются для чтения. | Использовать системную настройку яркости. Ручные изменения запоминаются для чтения. |
| `marks.sort_newest_description` | Most recent items first. | От последних добавленных к первым. | Сначала самые новые. |
| `marks.sort_oldest_description` | Oldest items first. | От первых добавленных к последним. | Сначала самые старые. |
| `reader.your_reading_position_stays_the_same_the_defaults_apply_when_you_c` | Resets the theme, interface fonts, display preferences and this book's text formatting to defaults. Other books keep their saved text settings. Your reading position stays the same. Changes take effect when you close Settings. | Тема, шрифты интерфейса, настройки экрана и текста этой книги вернутся к исходным значениям. Текст других книг и позиция чтения не изменятся. Изменения применятся после закрытия настроек. | Сбрасывает тему, шрифты интерфейса, настройки экрана и оформление текста этой книги к значениям по умолчанию. Другие книги сохраняют свои настройки текста. Позиция чтения не меняется. Изменения вступят в силу после закрытия настроек. |
| `search_panel.after_here_description` | Searches from the next page to the end of the book. | Ищет на всех следующих страницах, но не на предыдущих. | Ищет со следующей страницы до конца книги. |
| `search_panel.up_to_here_description` | Searches from the start of the book up to your current page. | Ищет на всех предыдущих страницах, но не после открытой. | Ищет от начала книги до текущей страницы. |
| `settings.animations_uncertain_description` | Animations may only work in light mode on this device. Turn this off if they don't look right. | На этом устройстве анимация может работать только в светлом режиме. Выключите её, если она работает некорректно. | На этом устройстве анимация может работать только в светлом режиме. Выключите её, если она выглядит неправильно. |
| `settings.beautifier_initials_description` | Turns styled drop caps into ordinary letters. | Превращать текстовые буквицы в обычные буквы. | Превращает оформленные буквицы в обычные буквы. |
| `settings.chapter_groups_current_description` | Expand the groups containing the current chapter (default). | Раскрывать группы, содержащие текущую главу. По умолчанию. | Раскрывать группы, содержащие текущую главу (по умолчанию). |
| `settings.hanging_punctuation_description` | The dashed lines show the text margins on a justified sample. | Пунктиром отмечены границы текста. Пример выровнен по ширине. Настройка действует во всех книгах. | Пунктирные линии показывают границы текста на примере с выравниванием по ширине. |
| `settings.inherit_header_footer_description` | New books copy the header and footer settings from the last book you opened, without changing books that already have their own settings. | Новые книги начинают с колонтитулов последней книги. Книги с сохранёнными настройками сохраняют свои. | Новые книги копируют настройки колонтитулов у последней открытой книги; книги, у которых уже есть свои настройки, не меняются. |
| `settings.landscape_columns_description` | Portrait mode always uses a single column. | В книжной ориентации используется одна колонка. Применяется ко всем книгам. | В книжной ориентации всегда используется одна колонка. |
| `settings.navigation_bar_chapters_description` | Preview the previous or next chapter (default). | Предпросмотр предыдущей или следующей главы. По умолчанию. | Предпросмотр предыдущей или следующей главы (по умолчанию). |
| `settings.normalization_chapters_description` | Still leave space above chapter-opening illustrations. | Сохранять отступ над иллюстрациями в начале глав. | Всё равно оставлять отступ над иллюстрациями в начале глав. |
| `settings.rendering_description` | Changing this will reload the book at your current page when you close Settings. | После закрытия настроек книга перезагрузится на текущем месте. | При изменении книга перезагрузится на текущей странице после закрытия настроек. |
| `settings.vertical_spacing_scope_protection_description` | Adjusts only when widow/orphan protection moves lines that would otherwise fit. | Корректирует свободное место, только если защита от висячих строк перенесла строки, которые иначе поместились бы. | Корректирует только там, где защита от висячих строк перенесла строки, которые иначе поместились бы. |
| `settings.widows_orphans_description` | Prevents single lines of a paragraph from sitting alone at the top or bottom of a page, which may leave extra space at the bottom of the previous page. | Убирает одиночные строки абзаца с краёв страницы. Их избегание может оставлять больше пустого места на предыдущей странице. Применяется ко всем книгам. | Не даёт одиночным строкам абзаца оставаться вверху или внизу страницы; из-за этого внизу предыдущей страницы может оставаться больше пустого места. |
| `settings.word_spacing_description` | Adjusts the width of spaces relative to the font's default, which can affect line breaks and page counts. Justified text may still stretch spaces as needed. | Меняет ширину пробела относительно обычного интервала шрифта. Это может изменить переносы строк и число страниц. Строки по ширине всё равно могут растягивать пробелы. Применяется ко всем книгам. | Меняет ширину пробелов относительно стандартной для шрифта; это может влиять на переносы строк и число страниц. В тексте, выровненном по ширине, пробелы всё равно могут растягиваться. |
| `sleep.arrange_book_only_description` | Only applies to this book. | Другие книги сохранят своё положение. | Действует только для этой книги. |
| `sleep.design_stock` | Stock | Встроенный экран сна | Встроенный |
| `stats.scope_hint` | Choose which parts of the book are included in book-wide page, word and reading-time totals. Applies to all books. | Выберите, какую часть книги учитывать при подсчёте страниц, слов и времени чтения. Настройка действует для всех книг. | Выберите, какие части книги учитывать в общих подсчётах страниц, слов и времени чтения. Действует для всех книг. |

40 косметических изменений (`...`→`…`, `’`→`'`, заглавные буквы в
заголовках) переводa не требуют; список печатает тот же инструмент.

## 3. Строки, которые короче английского (8)

| Ключ | Отношение RU/EN | Английский | Сейчас RU | Предлагается RU |
|---|---|---|---|---|
| `about.update_current` | 0.53 | No update needed, you are using the latest version! | У вас уже последняя версия! | Обновление не требуется: у вас последняя версия! |
| `settings.disable_features_description` | 0.53 | Maybe you find yourself not needing some of the features Kobalt offers. You can hide what you don't need. | Можно скрыть функции Kobalt, которыми вы не пользуетесь. | Возможно, некоторые функции Kobalt вам не нужны — их можно скрыть. |
| `library.remove_single_book_description` | 0.58 | This book is removed from your Library, but your reading progress won't be lost and the EPUB file will not be removed either. | Книга будет убрана из библиотеки. Прогресс чтения и файл EPUB сохранятся. | Книга будет убрана из библиотеки, но прогресс чтения не потеряется, а файл EPUB останется на месте. |
| `error.dictionary_lookup_did_not_return_a_definition` | 0.65 | Dictionary lookup did not return a definition. | Словарь не вернул определение. | Поиск по словарю не вернул определения. |
| `settings.time_remaining_format_description` | 0.68 | Applies to reading-time estimates in the header, footer and sleep screen. | Для оценки времени в колонтитулах и на экране сна. | Относится к оценке времени чтения в колонтитулах и на экране сна. |
| `sleep.letter_progress_off` | 0.67 | I have switched off. You were %1 of the way through %2%3. | Я выключен. Прочитано %1 книги «%2».%3 | без изменений: краткость здесь уместна, плейсхолдеры сохранены |
| `reader.your_reading_position…` | 0.83 | см. §2 | см. §2 | см. §2 |
| `settings.hide_nonlinear_fragments_description` | 1.20 | Skip non-linear sections when turning pages. Links, Chapters and page numbers can still open them. | Дополнительные разделы пропускаются при перелистывании, но открываются по ссылкам, из оглавления и по номерам страниц. | без изменений: два английских предложения переданы одним, смысл полный |

## 4. Сокращения относительно согласованного текста ревью (27)

При применении патча 010 часть согласованных формулировок была укорочена.
Для описаний это и даёт эффект «урезанного» текста на устройстве.

Правило предложения: **описания и сообщения** возвращаются к согласованному
тексту; **подписи кнопок, строки-значения и accessibility-имена** остаются
краткими.

| Ключ | Короче на | Согласовано в ревью | Сейчас в патче | Решение |
|---|---|---|---|---|
| `kosync.native_sync_title` | 33 | Эта книга синхронизируется через встроенную синхронизацию | Встроенная синхронизация | вернуть |
| `swipe_limits.description` | 27 | Задайте, где краевые свайпы останавливаются. Достигнув предела, свайпните снова, чтобы пройти дальше. | Задайте пределы свайпов по краю. Чтобы выйти за предел, проведите ещё раз. | вернуть |
| `settings.standalone_mode_off_description` | 25 | Книги из вашей библиотеки («Мои книги») снова будут открываться в Kobalt. Прогресс из автономного режима не будет скопирован во встроенный ридер. Для применения устройство перезапустится. | Книги из библиотеки («Мои книги») снова будут открываться в Kobalt. Прогресс из независимого режима не перенесётся во встроенный ридер. Устройство перезагрузится. | вернуть с термином «независимый режим» |
| `settings.standalone_mode_description` | 24 | Использовать Kobalt как отдельный ридер с собственной библиотекой, открываемый из своей вкладки. | Использовать Kobalt как отдельный ридер со своей библиотекой и вкладкой. | вернуть |
| `swipe_limits.description_brightness` | 23 | Задайте, где свайпы яркости останавливаются. Достигнув предела, свайпните снова, чтобы пройти дальше. | Задайте пределы регулировки яркости. Чтобы выйти за предел, проведите ещё раз. | вернуть |
| `kosync.native_sync_disabled` | 21 | Встроенная синхронизация устройства уже обрабатывает эту книгу автоматически, поэтому KOSync для неё отключён. | Для этой книги уже работает встроенная синхронизация устройства, поэтому KOSync отключён. | вернуть |
| `pocketbook.default_reader_off_description` | 21 | PocketBook будет использовать предыдущий ридер для каждого расширения. Вы по-прежнему можете выбрать Kobalt через «Открыть с помощью». | PocketBook вернёт прежнее приложение для каждого расширения. Kobalt останется доступен через «Открыть с помощью». | оставить (смысл полный, короче за счёт формулировки) |
| `annotations.end_on_previous_page` | 20 | Завершить выделение на предыдущей странице | До предыдущей страницы | оставить (подпись кнопки) |
| `annotations.page_action_failed` | 18 | Не удалось переместить выделение на эту страницу. | Не удалось перенести выделение. | вернуть |
| `settings.normalization_body_font_size_description` | 17 | Отображает основной текст выбранного размера, пропорционально масштабируя заголовки и сноски. Отключите, если размеры текста в книге выглядят неправильно. | Применяет выбранный размер к основному тексту, пропорционально меняя заголовки и сноски. Отключите, если размеры текста выглядят неверно. | вернуть |
| `library.remove_single_book_description` | 15 | Книга удалена из вашей библиотеки, но прогресс чтения не потерян, а файл EPUB не удалён. | Книга будет убрана из библиотеки. Прогресс чтения и файл EPUB сохранятся. | см. §3 |
| `settings.web_search_google_description` | 14 | Стандартный поиск Google. Может загружаться медленнее в браузерах E Ink. | Обычный поиск Google. Может медленно загружаться на E Ink. | вернуть |
| `native_ui.standalone_row_my_books` | 13 | Можно открывать книги из «Мои книги» | Открытие из «Моих книг» | оставить (строка-значение) |
| `settings.paragraph_indent_skip_opening` | 13 | Пропускать отступ в начале глав и разделов | Без отступа в начале разделов | вернуть (потеряны «главы») |
| `reader.memory_limit_warning` | 12 | Предупреждение о лимите памяти | Ограничение памяти | вернуть |
| `reader.memory_limit_warning_description` | 11 | Kobalt не может загрузить всю книгу в память сразу на вашем устройстве. С книгой всё в порядке, но есть пара ограничений: … | Kobalt не может загрузить всю книгу в память устройства сразу. С книгой всё в порядке, но есть ограничения: … | вернуть |
| `pocketbook.default_reader_off` | 10 | Восстановить по умолчанию | Вернуть прежние | вернуть «Вернуть по умолчанию» |
| `settings.zen_mode_subtitle` | 10 | Сосредоточьтесь на чтении. | Фокус на чтении. | оставить (подзаголовок строки) |
| `buttons.left_page` | 9 | Кнопка левой страницы | Левая кнопка | вернуть (accessibility-имя) |
| `buttons.right_page` | 9 | Кнопка правой страницы | Правая кнопка | вернуть (accessibility-имя) |
| `buttons.lower_page` | 8 | Нижняя кнопка страниц | Нижняя кнопка | вернуть (accessibility-имя) |
| `buttons.upper_page` | 8 | Верхняя кнопка страниц | Верхняя кнопка | вернуть (accessibility-имя) |
| `pocketbook.integration_standalone` | 9 | Просмотр и управление книгами в собственной библиотеке Kobalt. | Выбирайте книги и управляйте ими в библиотеке Kobalt. | вернуть |
| `settings.normalization_wrapper_margins` | 9 | Удалить дополнительные отступы контейнеров | Убрать лишние отступы контейнеров | оставить (подпись переключателя) |
| `settings.normalization_wrapper_margins_description` | 9 | Убирает боковые отступы в контейнерах глав. Включайте только если книги имеют нежелательные лишние отступы — это может удалить и намеренные. | Убирает боковые отступы контейнеров глав. Включайте, только если в книгах остались лишние отступы: настройка может убрать и нужные. | вернуть |
| `debug.radio_host_description` | 8 | Имитирует радиомодули устройства. Только desktop-сборка. | Имитирует радиомодули устройства. Только для ПК. | оставить (только desktop) |
| `native_ui.standalone_mode_note` | 8 | Kobalt отслеживает собственный прогресс, выделения и статистику в обоих режимах. При смене режима устройство перезапустится. | В обоих режимах Kobalt отдельно хранит прогресс, выделения и статистику. При смене режима устройство перезагрузится. | оставить (смысл полный) |

## 5. Ошибки и мелочи

| Ключ | Сейчас | Проблема | Предложение |
|---|---|---|---|
| `pocketbook.default_reader_off_title` | Вернуть прежнее приложения EPUB? | грамматическая ошибка (ср. род + род. падеж) | Вернуть прежние приложения для EPUB? |
| `settings.section_power` / `settings.section_power_savings` | Энергосбережение / Энергосбережение | два разных заголовка — одна строка | см. §1 |
| `settings.defaults` | Стандартные | подпись-прилагательное без существительного | По умолчанию |

## 6. Мёртвые ключи (26)

Апстрим удалил эти ключи, русские строки остались и никем не читаются:
`dictionaries.installing`, `dictionary_panel.dictionary_sources`,
`dictionary_panel.source`, `kosync.learn_more*` (3), `kosync.sideload_copy`,
`reader.bionic_description`, `settings.header_footer_weight`,
`settings.paragraph_choices_description`, `settings.rendering_summary`,
`settings.section_engine`, `settings.theme_*` (7), `settings.word_spacing_*`
(6), `settings.zen_mode_description`, `sleep.design_stock_brand`.

Их удаление — часть той же правки 010; поведение не меняется, но паритет
перестаёт врать о «2122 ключах».

## 7. План правки

1. Утвердить списки: §1 (терминология + выбор названия раздела), §2 (23),
   §3 (5), §4 (строки «вернуть»), §5, §6.
2. Обновить `assets/ru.strings` в патче `010-ru-localization.patch`
   (только значения; ключи форка — без изменений), пересчитать SHA-256 в
   `platforms/beta12/series.json`.
3. Прогнать `python3 doc/tools/strings-audit.py …` — ожидается 0 `stale`,
   0 `short` вне списка, 0 `orphan`; `missing` остаётся 0.
4. CI: `beta12.yml` (audit), `beta12-desktop.yml` (fork-тесты, включая
   `strings_locale`), `beta12-build.yml` (qt5-пакет) — правка меняет
   payload ассетов, поэтому нужен полный прогон, а не docs-only.
5. Device-визуализация: сверить RU-экраны настроек с
   `external/reports/22e866e/scr.zip` (те же экраны, 117 снимков) и
   проверить перенос длинных описаний на 6″/7″ — правка удлиняет часть
   строк, поэтому проверяются разрывы строк, высота строк и пагинация
   страниц настроек.

## 8. Почему это не поймал CI и что можно добавить

`kobalt_check_string_parity` сверяет только ключи; `stale` и `short`
требуют английского исходника предыдущей версии, а он не входит в форк-репозиторий.
Предлагается не менять сам CMake-гейт, а добавить `doc/tools/strings-audit.py`
в аудит-линию `platforms/beta12/audit.py`-стиля: отдельным шагом, который
получает `assets/en.strings` из экспортированного закреплённого апстрима и
падает только на `missing` и на новых `stale` (список исключений — этот
документ). Это отдельное решение, в текущей правке не требуется.

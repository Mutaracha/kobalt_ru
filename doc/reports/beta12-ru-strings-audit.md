# Аудит русского перевода beta12 против английского исходника

**Статус: правка применена в патче 010 (53 значения), CI не прогнан.**
Утверждение — сообщение пользователя от 21.12.2026 (списки ниже с его
поправками); правка внесена как обычный кодовый шаг, поэтому нужен полный
прогон (audit + desktop fork tests + qt5 package), а не docs-only.

**Зачем.** По скриншотам beta12 (`external/reports/archive/beta12/22e866e/scr.zip`,
117 снимков настроек) заголовок «Мелкие настройки» и часть описаний выглядели
урезанными. Причина — три разных класса расхождений, которых не видит
CI-гейт: `kobalt_check_string_parity` (`cmake/strings.cmake`) сверяет только
набор ключей и плейсхолдеры, но не смысл текста.

## 1. Что и с чем сравнивалось

| Артефакт | Источник |
|---|---|
| Английский исходник beta12 (рабочий) | `assets/en.strings` собранного дерева: pristine `288a2bdb…` + патчи серии (030/070 дописывают EN для форк-строк) |
| Русский оверлей beta12 (рабочий) | `assets/ru.strings` того же дерева: патчи 010 + 050 + 070 |
| Английский beta11 | `assets/en.strings` апстрима `9f74370…` |
| Русский beta11 | `assets/ru.strings` из `platforms/beta11/patches/010-ru-localization.patch` |
| Согласованный текст ревью | [beta12-strings-translation.md](beta12-strings-translation.md) |
| Визуальная сверка | `external/reports/archive/beta12/22e866e/scr.zip` (117 снимков), `external/reports/archive/beta12/3027d8f/` (комиксы) |

Сравнивать нужно **собранное** дерево, а не только patch 010: 26 ключей,
которые сначала выглядели «мёртвыми» (снятыми апстримом), на самом деле
восстановлены форком в `en.strings` патчами 030/070, а 29 «форк-ключей» —
это плюральные формы и строки языка интерфейса, которые тоже есть в EN.
После сборки наборы ключей совпадают: **2123 = 2123**, `missing` и `orphan`
равны нулю.

Команда (повторяемая, ничего не меняет на диске):

```bash
python3 scripts/prepare_source.py --version beta12     # build/source-beta12
python3 doc/tools/strings-audit.py \
    --en build/source-beta12/assets/en.strings \
    --ru build/source-beta12/assets/ru.strings \
    --en-previous <beta11>/assets/en.strings \
    --ru-previous platforms/beta11/patches/010-ru-localization.patch \
    --review doc/reports/beta12-strings-translation.md
```

Инструмент печатает категории `missing`, `orphan (dead)`, `fork_only`,
`stale (substantive)`, `stale (cosmetic)`, `short`, `abbreviated`; есть
`--json`, `--limit`, `--strict`. Он добавлен в `doc/tools/` по решению
пользователя; подключение к CI-линии — отдельное решение (§8).

## 2. Было и стало

| Категория | До правки | После правки | Комментарий |
|---|---|---|---|
| `missing` | 0 | 0 | паритет ключей держится |
| `orphan (dead)` | 0 | 0 | мёртвых ключей нет: EN содержит и форк-строки |
| `stale (substantive)` | 35 | 14 | остались только «без действий» (§5) |
| `stale (cosmetic)` | 42 | 41 | `...`→`…`, апострофы, заглавные — перевода не требуют |
| `short` | 9 | 5 | остались принятые/утверждённые формы (§6) |
| `abbreviated` | 27 | 10 | остались подписи и утверждённые пользователем строки (§7) |

Изменено 53 значения в `assets/ru.strings` патча 010; SHA-256 серии
пересчитан в `platforms/beta12/series.json`.

## 3. Терминология (утверждено)

| Ключ | Было | Английский | Стало |
|---|---|---|---|
| `settings.section_nitpicks` | Мелкие настройки | Nitpicks | **Тонкая настройка** |
| `settings.defaults` (вкладка) | Стандартные | Defaults | **Базовые** |
| `settings.section_power` | Энергосбережение | Power Management | **Управление питанием** |
| `settings.section_power_savings` | Энергосбережение | Power Savings | **Экономия энергии** |

`settings.defaults` переименован повторно после прогона `d41ccff`: строка
«По умолчанию» не помещалась в боковом меню настроек, поэтому раздел называется
«Базовые»; ключ, порядок разделов и раскладка не менялись, в тесте
`tests/unit/ui/ru_control_ui.cpp` ожидание обновлено на «БАЗОВЫЕ».

Два последних раньше были одной строкой при разных английских заголовках;
«Стандартные» — прилагательное без существительного в тесной вкладке.

## 4. Устаревшие описания — применено (23)

Английский текст изменился в beta12, русский остался от beta11; часть строк
обещала то, чего больше нет («Применяется ко всем книгам», «яркость
Android»).

| Ключ | Английский (beta12) | Было RU | Стало RU |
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
| `settings.beautifier_initials_description` | Turns styled drop caps into ordinary letters. | Превращать текстовые буквицы в обычные буквы. | Превращает текстовые буквицы в обычные буквы. *(формулировка пользователя)* |
| `settings.chapter_groups_current_description` | Expand the groups containing the current chapter (default). | Раскрывать группы, содержащие текущую главу. По умолчанию. | Раскрывать группы, содержащие текущую главу (по умолчанию). |
| `settings.hanging_punctuation_description` | The dashed lines show the text margins on a justified sample. | Пунктиром отмечены границы текста. Пример выровнен по ширине. Настройка действует во всех книгах. | Пунктирные линии показывают границы текста на примере с выравниванием по ширине. |
| `settings.inherit_header_footer_description` | New books copy the header and footer settings from the last book you opened, without changing books that already have their own settings. | Новые книги начинают с колонтитулов последней книги. Книги с сохранёнными настройками сохраняют свои. | Новые книги копируют настройки колонтитулов у последней открытой книги; книги, у которых уже есть свои настройки, не меняются. |
| `settings.landscape_columns_description` | Portrait mode always uses a single column. | В книжной ориентации используется одна колонка. Применяется ко всем книгам. | В книжной ориентации всегда используется одна колонка. |
| `settings.navigation_bar_chapters_description` | Preview the previous or next chapter (default). | Предпросмотр предыдущей или следующей главы. По умолчанию. | Предпросмотр предыдущей или следующей главы (по умолчанию). |
| `settings.normalization_chapters_description` | Still leave space above chapter-opening illustrations. | Сохранять отступ над иллюстрациями в начале глав. | Сохранять отступ над иллюстрациями в начале глав. *(формулировка пользователя, оставлена)* |
| `settings.rendering_description` | Changing this will reload the book at your current page when you close Settings. | После закрытия настроек книга перезагрузится на текущем месте. | После закрытия настроек книга перезагрузится на текущем месте. *(формулировка пользователя, оставлена)* |
| `settings.vertical_spacing_scope_protection_description` | Adjusts only when widow/orphan protection moves lines that would otherwise fit. | Корректирует свободное место, только если защита от висячих строк перенесла строки, которые иначе поместились бы. | Корректирует только там, где защита от висячих строк перенесла строки, которые иначе поместились бы. |
| `settings.widows_orphans_description` | Prevents single lines of a paragraph from sitting alone at the top or bottom of a page, which may leave extra space at the bottom of the previous page. | Убирает одиночные строки абзаца с краёв страницы. Их избегание может оставлять больше пустого места на предыдущей странице. Применяется ко всем книгам. | Не даёт одиночным строкам абзаца оставаться вверху или внизу страницы; из-за этого внизу предыдущей страницы может оставаться больше пустого места. |
| `settings.word_spacing_description` | Adjusts the width of spaces relative to the font's default, which can affect line breaks and page counts. Justified text may still stretch spaces as needed. | Меняет ширину пробела относительно обычного интервала шрифта. Это может изменить переносы строк и число страниц. Строки по ширине всё равно могут растягивать пробелы. Применяется ко всем книгам. | Меняет ширину пробелов относительно стандартной для шрифта; это может влиять на переносы строк и число страниц. В тексте, выровненном по ширине, пробелы всё равно могут растягиваться. |
| `sleep.arrange_book_only_description` | Only applies to this book. | Другие книги сохранят своё положение. | Действует только для этой книги. |
| `sleep.design_stock` | Stock | Встроенный экран сна | Встроенный |
| `stats.scope_hint` | Choose which parts of the book are included in book-wide page, word and reading-time totals. Applies to all books. | Выберите, какую часть книги учитывать при подсчёте страниц, слов и времени чтения. Настройка действует для всех книг. | Выберите, какие части книги учитывать в общих подсчётах страниц, слов и времени чтения. Действует для всех книг. |

## 5. Остались помечены `stale` (14) — действий не требуют

| Причина | Ключи |
|---|---|
| EN перешёл с литерала на `%1`, RU уже с плейсхолдером | `annotations.summary_one`, `chapter_contents.summary_one`, `library.count_one` |
| EN переписан, RU уже передаёт новый смысл | `kosync.learn_more_description`, `kosync.sideload_copy`, `reader.bionic_description`, `settings.header_footer_weight`, `settings.paragraph_choices_description`, `settings.rendering_summary`, `settings.theme_selection`, `settings.zen_mode_description`, `sleep.design_stock_brand` |
| Формулировка утверждена пользователем и совпадает с прежней | `settings.normalization_chapters_description`, `settings.rendering_description` |

Эти строки — постоянные исключения для будущего CI-гейта (§8), а не долг.

## 6. Остались помечены `short` (5) — приняты

| Ключ | Почему оставлено |
|---|---|
| `settings.disable_features_description` | утверждённый пользователем текст короче двух английских предложений по смыслу, а не по содержанию |
| `sleep.letter_progress_off` | краткость уместна, плейсхолдеры сохранены |
| `search_panel.up_to_here_description` | утверждённая формулировка (0.68 от EN) |
| `search_panel.search_in_progress` | форк-строка «Идёт поиск, дождитесь результата» — укладывается в 0.70 порога |
| `settings.hide_nonlinear_fragments_description` | два английских предложения переданы одним, отношение 1.2 — ложное срабатывание |

## 7. Остались помечены `abbreviated` (10) — решения по правилу

Правило: **описания и сообщения** возвращаются к согласованному тексту;
**подписи кнопок, строки-значения и accessibility-имена** остаются краткими.

- Возвращены (в §4 и в этом же патче): `kosync.native_sync_title`,
  `settings.standalone_mode_description`, `settings.standalone_mode_off_description`,
  `kosync.native_sync_disabled`, `annotations.page_action_failed`,
  `settings.normalization_body_font_size_description`,
  `settings.web_search_google_description`, `settings.paragraph_indent_skip_opening`,
  `reader.memory_limit_warning`, `reader.memory_limit_warning_description`,
  `pocketbook.integration_standalone`, `settings.normalization_wrapper_margins_description`,
  `buttons.left_page`, `buttons.right_page`, `buttons.lower_page`, `buttons.upper_page`,
  `pocketbook.default_reader_off`.
- Оставлены краткими: `annotations.end_on_previous_page`,
  `native_ui.standalone_row_my_books`, `settings.zen_mode_subtitle`,
  `settings.normalization_wrapper_margins`, `debug.radio_host_description`,
  `native_ui.standalone_mode_note`, `pocketbook.default_reader_off_description`.
- Заменены по формулировке пользователя: `swipe_limits.description`,
  `swipe_limits.description_brightness`, `swipe_limits.title`
  («Диапазон значений»), плюс `swipe_limits.enter_value`,
  `swipe_limits.highest/lowest*` — уже совпадали.

## 8. Ошибки и мелочи

| Ключ | Было | Проблема | Стало |
|---|---|---|---|
| `pocketbook.default_reader_off_title` | Вернуть прежнее приложения EPUB? | грамматическая ошибка (ср. род + род. падеж) | Вернуть прежние приложения для EPUB? |
| `settings.section_power` / `_power_savings` | Энергосбережение / Энергосбережение | две разные рубрики — одна строка | см. §3 |
| `settings.defaults` | Стандартные | прилагательное без существительного | Базовые |

## 9. Что дальше

1. CI: `beta12.yml` (audit), `beta12-desktop.yml` (fork-тесты, включая
   `strings_locale`), `beta12-build.yml` (qt5-пакет) — правка меняет payload
   ассетов.
2. Device: сверить те же экраны настроек с `external/reports/archive/beta12/22e866e/scr.zip`
   и проверить перенос удлинённых описаний на 6″/7″ (разрывы строк, высота
   строк, пагинация страниц настроек).
3. Отдельное решение: подключить `strings-audit.py` к аудит-линии CI
   (получать EN из экспортированного закреплённого апстрима, падать на
   `missing` и на новых `stale` вне списка §5). Пока это ручной инструмент.

**Чего НЕ делалось:** ревью-документ
[beta12-strings-translation.md](beta12-strings-translation.md) не переписывался
— он остаётся записью предложений; фактические значения — в патче 010.

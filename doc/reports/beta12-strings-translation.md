# Beta 12: новые и изменённые строки для перевода

**Контекст:** upstream beta.12 добавила 188 новых строк и существенно изменила 129
(ещё 26 изменились косметически — `...`→`…`, кавычки — русский перевод не
требует обновления).

Тон перевода: обращение на «вы», краткие формы для UI-элементов, `…` вместо
`...` (как в существующем ru.strings). Собственные имена (Kobalt, Kobo,
Kindle, PocketBook, KOSync, Wi-Fi, Bluetooth, DuckDuckGo, Wikipedia,
KOReader) не переводятся.

---

## Часть A. Новые строки (188) — требуется перевод

### A1. activity (1)

| Ключ | EN | Предлагаемый RU |
|---|---|---|
| `activity.finish_needs_reading` | read more for an estimate | прочтите больше для оценки |

### A2. annotations (4)

| Ключ | EN | Предлагаемый RU |
|---|---|---|
| `annotations.adjust_selection` | Adjust selection | Изменить выделение |
| `annotations.end_on_previous_page` | End selection at previous page | Завершить выделение на предыдущей странице |
| `annotations.extend_next_page` | Extend to next page | Продлить на следующую страницу |
| `annotations.page_action_failed` | Could not move the selection to that page. | Не удалось переместить выделение на эту страницу. |

### A3. buttons (4)

| Ключ | EN | Предлагаемый RU |
|---|---|---|
| `buttons.left_page` | Left page button | Кнопка левой страницы |
| `buttons.lower_page` | Lower page button | Нижняя кнопка страниц |
| `buttons.right_page` | Right page button | Кнопка правой страницы |
| `buttons.upper_page` | Upper page button | Верхняя кнопка страниц |

### A4. common / components (2)

| Ключ | EN | Предлагаемый RU |
|---|---|---|
| `common.apply` | Apply | Применить |
| `components.bluetooth_connected` | Bluetooth device connected | Устройство Bluetooth подключено |

### A5. connections (11) — новое окно Wi-Fi/Bluetooth

| Ключ | EN | Предлагаемый RU |
|---|---|---|
| `connections.bluetooth` | Bluetooth | Bluetooth |
| `connections.bluetooth_connected` | Connected | Подключено |
| `connections.bluetooth_not_connected` | On, not connected | Включён, не подключено |
| `connections.bluetooth_turns_on_wifi` | Off. Turning it on also turns on Wi-Fi. | Выключен. Включение также включает Wi-Fi. |
| `connections.open` | Wi-Fi and Bluetooth | Wi-Fi и Bluetooth |
| `connections.title` | Connections | Подключения |
| `connections.turning_off` | Turning off… | Выключение… |
| `connections.turning_on` | Turning on… | Включение… |
| `connections.wifi` | Wi-Fi | Wi-Fi |
| `connections.wifi_connected` | Connected | Подключено |
| `connections.wifi_not_connected` | On, not connected | Включён, не подключено |

### A6. debug (13) — симуляция радиомодулей (только desktop)

| Ключ | EN | Предлагаемый RU |
|---|---|---|
| `debug.radio_host` | Radio host | Хост радиомодулей |
| `debug.radio_host_description` | Simulates the radios of a device. Desktop builds only. | Имитирует радиомодули устройства. Только desktop-сборка. |
| `debug.radio_kobo4` | Kobo 4.x | Kobo 4.x |
| `debug.radio_kobo4_description` | Turning Bluetooth on turns Wi-Fi on. | Включение Bluetooth включает Wi-Fi. |
| `debug.radio_kobo4_no_bluetooth` | Kobo 4.x without Bluetooth | Kobo 4.x без Bluetooth |
| `debug.radio_kobo4_no_bluetooth_description` | Wi-Fi only. | Только Wi-Fi. |
| `debug.radio_kobo6` | Kobo 6.x | Kobo 6.x |
| `debug.radio_kobo6_description` | Wi-Fi and Bluetooth are separate. | Wi-Fi и Bluetooth независимы. |
| `debug.radio_none` | No radio control | Без управления радиомодулями |
| `debug.radio_none_description` | Like Android. The Wi-Fi and Bluetooth button is hidden. | Как на Android. Кнопка Wi-Fi и Bluetooth скрыта. |
| `debug.section_radios` | Simulated radios | Имитация радиомодулей |
| `debug.slow_radios` | Slow radio changes | Медленное переключение |
| `debug.slow_radios_description` | Adds a 3-second delay to radio toggles so you can test the loading state. | Добавляет 3-секундную задержку при переключении для проверки состояния загрузки. |

### A7. dictionaries (6)

| Ключ | EN | Предлагаемый RU |
|---|---|---|
| `dictionaries.extracting` | Extracting… | Извлечение… |
| `dictionaries.indexing` | Indexing… | Индексация… |
| `dictionaries.wifi_description` | The dictionary download could not connect. | Не удалось подключиться для загрузки словаря. |
| `dictionaries.wifi_download` | Turn on Wi-Fi and download | Включить Wi-Fi и загрузить |
| `dictionaries.wifi_failed` | Could not connect to Wi-Fi. Check that airplane mode is off and a saved network is available. | Не удалось подключиться к Wi-Fi. Проверьте, что авиарежим выключен и есть сохранённая сеть. |
| `dictionaries.wifi_title` | Connect to Wi-Fi? | Подключиться к Wi-Fi? |

### A8. dictionary_panel (4)

| Ключ | EN | Предлагаемый RU |
|---|---|---|
| `dictionary_panel.search_web` | Search the Web | Искать в Интернете |
| `dictionary_panel.search_wikipedia` | Search Wikipedia | Искать в Википедии |
| `dictionary_panel.word_saved` | This word is currently saved in My Words. | Это слово сохранено в «Мои слова». |
| `dictionary_panel.word_unsaved` | This word has not been saved yet. | Это слово ещё не сохранено. |

### A9. kindle (3) — экраны запуска Kindle

| Ключ | EN | Предлагаемый RU |
|---|---|---|
| `kindle.starting_kobalt` | STARTING, PLEASE WAIT | ЗАПУСК, ПОДОЖДИТЕ |
| `kindle.returning_to_home` | RETURNING TO KINDLE | ВОЗВРАТ В KINDLE |
| `kindle.restarting_home` | Restarting Kindle Home. This may take a few minutes. | Перезапуск Kindle Home. Это может занять несколько минут. |

### A10. kosync (4)

| Ключ | EN | Предлагаемый RU |
|---|---|---|
| `kosync.kobo_local_data` | Your annotations, bookmarks and saved words are stored only on this device because their format isn't compatible with Kobo's database. | Ваши заметки, закладки и сохранённые слова хранятся только на этом устройстве, так как их формат несовместим с базой данных Kobo. |
| `kosync.native_local_data` | Your annotations, bookmarks and saved words are only stored on this device. | Ваши заметки, закладки и сохранённые слова хранятся только на этом устройстве. |
| `kosync.native_sync_disabled` | Your device's built-in sync already handles this book automatically, so KOSync is disabled for it. | Встроенная синхронизация устройства уже обрабатывает эту книгу автоматически, поэтому KOSync для неё отключён. |
| `kosync.native_sync_title` | This book is syncing via built-in sync | Эта книга синхронизируется через встроенную синхронизацию |

### A11. library (1)

| Ключ | EN | Предлагаемый RU |
|---|---|---|
| `library.remove_single_book_description` | This book is removed from your Library, but your reading progress won't be lost and the EPUB file will not be removed either. | Книга удалена из вашей библиотеки, но прогресс чтения не потерян, а файл EPUB не удалён. |

### A12. native_ui (11) — Standalone Mode

| Ключ | EN | Предлагаемый RU |
|---|---|---|
| `native_ui.applying_standalone_mode` | Applying Standalone Mode | Применение автономного режима |
| `native_ui.build` | Build | Сборка |
| `native_ui.manage_kobalt` | Manage Kobalt | Управление Kobalt |
| `native_ui.no` | No | Нет |
| `native_ui.standalone_mode_note` | Kobalt tracks its own progress, highlights and statistics in both modes. Your device will restart when you change this. | Kobalt отслеживает собственный прогресс, выделения и статистику в обоих режимах. При смене режима устройство перезапустится. |
| `native_ui.standalone_off` | Off | Выкл. |
| `native_ui.standalone_on` | On | Вкл. |
| `native_ui.standalone_row_activity` | Reading time in Activity | Время чтения в Активности |
| `native_ui.standalone_row_my_books` | Can open books from My Books | Можно открывать книги из «Мои книги» |
| `native_ui.standalone_row_progress` | Progress in My Books | Прогресс в «Мои книги» |
| `native_ui.yes` | Yes | Да |

### A13. pocketbook (17) — интеграция PocketBook

| Ключ | EN | Предлагаемый RU |
|---|---|---|
| `pocketbook.integration` | PocketBook integration | Интеграция PocketBook |
| `pocketbook.integration_intro` | How would you like to use Kobalt? | Как вы хотите использовать Kobalt? |
| `pocketbook.integration_default` | Keep browsing in the PocketBook Library. EPUBs you open there will open in Kobalt. | Продолжить обзор в библиотеке PocketBook. Открытые там EPUB откроются в Kobalt. |
| `pocketbook.standalone` | Use Standalone Mode | Автономный режим |
| `pocketbook.integration_standalone` | Browse and manage books in Kobalt's own Library. | Просмотр и управление книгами в собственной библиотеке Kobalt. |
| `pocketbook.change_default` | To change this later, open Kobalt from PocketBook's Applications menu. | Чтобы изменить позже, откройте Kobalt из меню «Приложения» PocketBook. |
| `pocketbook.change_standalone` | To change this later, open More (⋯) > PocketBook integration in Kobalt's Library. | Чтобы изменить позже, откройте «Ещё» (⋯) > Интеграция PocketBook в библиотеке Kobalt. |
| `pocketbook.continue` | Continue | Продолжить |
| `pocketbook.finish` | Finish | Готово |
| `pocketbook.integration_restore_error` | PocketBook could not change the default EPUB reader. Standalone Mode is off. Choose a mode to try again. | PocketBook не смог сменить ридер EPUB по умолчанию. Автономный режим выключен. Выберите режим, чтобы повторить. |
| `pocketbook.integration_error` | Couldn't update the EPUB readers. Check that the device storage is writable and the EPUB entries in extensions.cfg are valid. | Не удалось обновить ридеры EPUB. Проверьте, что хранилище устройства доступно для записи, а записи EPUB в extensions.cfg корректны. |
| `pocketbook.default_reader` | Use Kobalt as the default EPUB reader | Использовать Kobalt как ридер EPUB по умолчанию |
| `pocketbook.default_reader_description` | Open EPUB and EPUB3 books from PocketBook in Kobalt. | Открывать книги EPUB и EPUB3 из PocketBook в Kobalt. |
| `pocketbook.default_reader_off_title` | Restore the previous EPUB readers? | Восстановить предыдущие ридеры EPUB? |
| `pocketbook.default_reader_off_description` | PocketBook will use the previous default for each extension. You can still select Kobalt in Open with. | PocketBook будет использовать предыдущий ридер для каждого расширения. Вы по-прежнему можете выбрать Kobalt через «Открыть с помощью». |
| `pocketbook.default_reader_off` | Restore defaults | Восстановить по умолчанию |
| `pocketbook.no_book` | PocketBook opened Kobalt without a readable EPUB. Select the book again in PocketBook's Library. | PocketBook открыл Kobalt без читаемого EPUB. Выберите книгу снова в библиотеке PocketBook. |

### A14. reader (3)

| Ключ | EN | Предлагаемый RU |
|---|---|---|
| `reader.memory_limit_warning` | Memory Limit Warning | Предупреждение о лимите памяти |
| `reader.memory_limit_warning_description` | Kobalt can't load this whole book into memory at once on your device. Your book is fine, with a couple of limits:\n\n- Chapters load one at a time to keep page turns fast\n- Book page counts are estimated\n\nYou won't see this warning again for this book. | Kobalt не может загрузить всю книгу в память сразу на вашем устройстве. С книгой всё в порядке, но есть пара ограничений:\n\n- Главы загружаются по одной для быстрого перелистывания\n- Количество страниц оценивается\n\nЭто предупреждение больше не появится для этой книги. |
| `reader.today_minutes` | You've read for %1 minutes today | Сегодня вы прочитали %1 мин |

### A15. reading_card (2)

| Ключ | EN | Предлагаемый RU |
|---|---|---|
| `reading_card.collapse` | Collapse panel | Свернуть панель |
| `reading_card.expand` | Expand panel | Развернуть панель |

### A16. search_panel (7) — новый поиск (whole-word/case)

| Ключ | EN | Предлагаемый RU |
|---|---|---|
| `search_panel.back_to_results` | Return to search | Вернуться к поиску |
| `search_panel.match_case` | Match case | С учётом регистра |
| `search_panel.matches_by_page` | %1 %2 | %1 %2 |
| `search_panel.matches_so_far_by_page` | %1 %2 so far | %1 %2 пока |
| `search_panel.options` | Search options | Параметры поиска |
| `search_panel.show_previous_results` | Show previous search results | Показать предыдущие результаты |
| `search_panel.whole_words` | Whole words only | Только слова целиком |

### A17. settings (79)

| Ключ | EN | Предлагаемый RU |
|---|---|---|
| `settings.automatic_book_opening_standalone` | Not used in Standalone Mode. My Books always opens the built-in reader. | Не используется в автономном режиме. «Мои книги» всегда открывает встроенный ридер. |
| `settings.bold_mode_subtitle` | Bolds first letters. | Жирные заглавные буквы. |
| `settings.dark_mode_subtitle` | White text on black. | Белый текст на чёрном. |
| `settings.dictionary_alignment` | Text alignment | Выравнивание текста |
| `settings.dictionary_alignment_center` | Center | По центру |
| `settings.dictionary_alignment_default` | Default | По умолчанию |
| `settings.dictionary_alignment_left` | Left | По левому краю |
| `settings.dictionary_alignment_right` | Right | По правому краю |
| `settings.disable_warmth_swipes` | Disable warmth swipes | Отключить свайпы теплоты |
| `settings.disable_warmth_swipes_description` | Swiping along the right edge no longer changes warmth. | Свайп по правому краю больше не меняет теплоту. |
| `settings.header_footer_weight_sample` | Sample / SAMPLE | Образец / ОБРАЗЕЦ |
| `settings.ignore_inactive_reading_time` | Ignore inactive reading time | Не учитывать неактивное время |
| `settings.ignore_inactive_reading_time_description` | Pause Kobalt's reading timer while the reading menu or Settings is open. | Приостанавливать таймер чтения, пока открыто меню или Настройки. |
| `settings.immediately_save_highlight` | Immediately save highlight | Сохранять выделение сразу |
| `settings.immediately_save_highlight_description` | Lift your finger to save with the last saved color and style. | Отпустите палец для сохранения с последними цветом и стилем. |
| `settings.long_press_duration` | Long press duration | Длительность долгого нажатия |
| `settings.long_press_hint` | How long to hold the reading page to trigger a long press. Increase this if you accidentally look up words when trying to turn the page. | Как долго удерживать страницу для долгого нажатия. Увеличьте, если случайно ищете слова при попытке перелистнуть страницу. |
| `settings.menu_gesture` | Open reader menu | Открытие меню ридера |
| `settings.menu_gesture_hint` | Start swipes in the middle third of the page width. | Начинайте свайп в средней трети ширины страницы. |
| `settings.menu_gesture_swipe_down` | Swipe down | Свайп вниз |
| `settings.menu_gesture_swipe_up` | Swipe up | Свайп вверх |
| `settings.menu_gesture_tap` | Tap | Касание |
| `settings.menu_gesture_tap_default` | Tap (default) | Касание (по умолчанию) |
| `settings.menu_gesture_tap_or_swipe` | Tap or swipe (both) | Касание или свайп (оба) |
| `settings.menu_reading_time` | Reading time in status bar | Время чтения в статус-баре |
| `settings.menu_reading_time_description` | Choose what appears above the reading menu after five minutes of reading. | Выберите, что отображать над меню чтения после пяти минут чтения. |
| `settings.menu_reading_time_off` | Hide reading time in the status bar. | Скрывать время чтения в статус-баре. |
| `settings.menu_reading_time_preview` | "%1" | «%1» |
| `settings.nitpicks_description` | Set up Kobalt exactly the way you like it. | Настройте Kobalt под себя. |
| `settings.nitpicks_page_numbers` | Page numbers | Номера страниц |
| `settings.nitpicks_progress` | Progress and time remaining | Прогресс и оставшееся время |
| `settings.nitpicks_startup` | Startup | Запуск |
| `settings.nitpicks_typography` | Typography | Типографика |
| `settings.normalization_blank_pages` | Skip blank pages | Пропускать пустые страницы |
| `settings.normalization_blank_pages_description` | Omits blank pages from the book's layout. | Исключает пустые страницы из вёрстки книги. |
| `settings.normalization_body_font_size` | Normalize body text size | Нормализовать размер основного текста |
| `settings.normalization_body_font_size_description` | Displays the main body text at your chosen font size while scaling headings and notes proportionally. Turn this off if a book's text sizes look wrong. | Отображает основной текст выбранного размера, пропорционально масштабируя заголовки и сноски. Отключите, если размеры текста в книге выглядят неправильно. |
| `settings.normalization_preset` | Preset | Пресет |
| `settings.normalization_section_ink` | Color and weight | Цвет и насыщенность |
| `settings.normalization_section_page` | Page | Страница |
| `settings.normalization_section_text` | Text | Текст |
| `settings.normalization_wrapper_margins` | Remove additional wrapper margins | Удалить дополнительные отступы контейнеров |
| `settings.normalization_wrapper_margins_description` | Strips side margins on full-chapter containers. Only turn this on if books still have unwanted extra indentation, as it can also remove intentional indents. | Убирает боковые отступы в контейнерах глав. Включайте только если книги имеют нежелательные лишние отступы — это может удалить и намеренные. |
| `settings.paragraph_indent_skip_opening` | Skip indent at chapter and section starts | Пропускать отступ в начале глав и разделов |
| `settings.paragraph_indent_skip_opening_description` | Includes scene breaks. Results depend on the book file's structure. | Включая разделители сцен. Результат зависит от структуры файла книги. |
| `settings.restart_now` | Restart now | Перезапустить сейчас |
| `settings.section_dictionary_and_footnotes` | Dictionary and Footnotes | Словарь и сноски |
| `settings.section_experimental` | Experimental | Экспериментальное |
| `settings.section_power_savings` | Power Savings | Энергосбережение |
| `settings.softer_dividers` | Softer dividers | Мягкие разделители |
| `settings.softer_dividers_description` | Reduces the contrast of separators in menus and panels. | Снижает контраст разделителей в меню и панелях. |
| `settings.space_width` | Space width | Ширина пробела |
| `settings.standalone_mode` | Standalone Mode | Автономный режим |
| `settings.standalone_mode_description` | Use Kobalt as a separate reader with its own library, opened from its own tab. | Использовать Kobalt как отдельный ридер с собственной библиотекой, открываемый из своей вкладки. |
| `settings.standalone_mode_off_description` | Books in your library (My Books) will open in Kobalt again. Reading progress from Standalone Mode won't be copied to the built-in reader. Your device will restart to apply this. | Книги из вашей библиотеки («Мои книги») снова будут открываться в Kobalt. Прогресс из автономного режима не будет скопирован во встроенный ридер. Для применения устройство перезапустится. |
| `settings.standalone_mode_off_title` | Turn off Standalone Mode? | Выключить автономный режим? |
| `settings.standalone_mode_on_description` | Kobalt will use its own Library and track its own reading progress, like KOReader. Books in your built-in library (My Books) always open in the built-in reader, and Kobalt no longer shares progress and reading sessions with it. Your device will restart to apply this change. | Kobalt будет использовать собственную библиотеку и отслеживать прогресс чтения, как KOReader. Книги из встроенной библиотеки («Мои книги») всегда открываются во встроенном ридере, и Kobalt больше не делит с ним прогресс и сессии чтения. Для применения устройство перезапустится. |
| `settings.standalone_mode_on_title` | Turn on Standalone Mode? | Включить автономный режим? |
| `settings.swipe_limits` | Edge swipe limits | Ограничения краевых свайпов |
| `settings.tap_zones_swipe_down_hint` | Swipe down in the middle third of the page width to open the menu. Page-turn zones apply when taps are enabled. | Свайп вниз в средней трети ширины страницы открывает меню. Зоны перелистывания действуют при включённых касаниях. |
| `settings.tap_zones_swipe_up_hint` | Swipe up in the middle third of the page width to open the menu. Page-turn zones apply when taps are enabled. | Свайп вверх в средней трети ширины страницы открывает меню. Зоны перелистывания действуют при включённых касаниях. |
| `settings.tap_zones_tap_or_swipe_hint` | Tap the marked area or swipe up or down in the middle third of the page width. | Коснитесь отмеченной зоны или свайпните вверх/вниз в средней трети ширины страницы. |
| `settings.text_size_large_print` | Kobo's Large Print is on, so interface text starts at %1. | Крупный шрифт Kobo включён, поэтому интерфейс начинается с %1. |
| `settings.text_size_sample_description` | This is how large a description will look. | Так будет выглядеть размер описания. |
| `settings.text_size_sample_second_description` | Longer descriptions wrap onto a second line, like this one does. | Длинные описания переносятся на вторую строку, как это. |
| `settings.text_size_sample_second_title` | Another row | Другая строка |
| `settings.text_size_sample_title` | Row title | Заголовок строки |
| `settings.text_size_system` | Your system text size is larger, so interface text starts at %1. | Системный размер текста больше, поэтому интерфейс начинается с %1. |
| `settings.text_size_title` | Text size | Размер текста |
| `settings.theming_description` | Customize how Kobalt looks. | Настройте внешний вид Kobalt. |
| `settings.ui_font_weight` | UI Font Weight | Насыщенность шрифта интерфейса |
| `settings.ui_font_weight_sample` | Sample | Образец |
| `settings.web_search_duckduckgo` | DuckDuckGo Lite | DuckDuckGo Lite |
| `settings.web_search_duckduckgo_description` | No JavaScript. Recommended for e-ink. | Без JavaScript. Рекомендуется для E Ink. |
| `settings.web_search_google` | Google | Google |
| `settings.web_search_google_description` | Standard Google search. May load slower on e-ink browsers. | Стандартный поиск Google. Может загружаться медленнее в браузерах E Ink. |
| `settings.web_search_provider` | Web search provider | Поисковый провайдер |
| `settings.web_search_provider_description` | Used by Search the Web in the dictionary. | Используется функцией «Искать в Интернете» в словаре. |
| `settings.zen_mode_subtitle` | Focus on reading. | Сосредоточьтесь на чтении. |

### A18. standalone (4)

| Ключ | EN | Предлагаемый RU |
|---|---|---|
| `standalone.open` | Open Library | Открыть библиотеку |
| `standalone.panel_body` | Kobalt is installed and currently set to Standalone Mode, which means it's no longer integrated with your Kobo's books. | Kobalt установлен в автономном режиме и больше не интегрирован с книгами вашего Kobo. |
| `standalone.panel_body_tolino` | Kobalt is installed and currently set to Standalone Mode, which means it's no longer integrated with your tolino's books. | Kobalt установлен в автономном режиме и больше не интегрирован с книгами вашего tolino. |
| `standalone.tab` | Kobalt | Kobalt |

### A19. swipe_limits (11) — ограничения краевых свайпов

| Ключ | EN | Предлагаемый RU |
|---|---|---|
| `swipe_limits.description` | Set where edge swipes stop. Once you hit a limit, swipe again to go past it. | Задайте, где краевые свайпы останавливаются. Достигнув предела, свайпните снова, чтобы пройти дальше. |
| `swipe_limits.description_brightness` | Set where brightness swipes stop. Once you hit a limit, swipe again to go past it. | Задайте, где свайпы яркости останавливаются. Достигнув предела, свайпните снова, чтобы пройти дальше. |
| `swipe_limits.enter_value` | Enter a percentage from %1 to %2. | Введите значение от %1 до %2. |
| `swipe_limits.highest` | Max | Макс. |
| `swipe_limits.highest_brightness` | Maximum brightness | Максимальная яркость |
| `swipe_limits.highest_warmth` | Maximum warmth | Максимальная теплота |
| `swipe_limits.lowest` | Min | Мин. |
| `swipe_limits.lowest_brightness` | Minimum brightness | Минимальная яркость |
| `swipe_limits.lowest_warmth` | Minimum warmth | Минимальная теплота |
| `swipe_limits.set` | Set | Задать |
| `swipe_limits.title` | Edge swipe limits | Ограничения краевых свайпов |

### A20. text_presets (1)

| Ключ | EN | Предлагаемый RU |
|---|---|---|
| `text_presets.example_editorial` | Editorial | Editorial |

> `Editorial` — название пресета (как `Book`/`Web`); оставляем без перевода.

---

## Часть B. Существенно изменённые строки (129) — требуется проверка перевода

26 строк изменились косметически (`...`→`…`, `’`→`'`) — русский перевод не
требует обновления. Ниже — только строки с изменённым смыслом. Знак ⚠ —
изменение требует обновления русского перевода.

### B1. about (1)

| Ключ | EN (было → стало) | Действие |
|---|---|---|
| `about.available_notice` | "Updating saves…" → "Updating **will** save…" | ⚠ Обновить: «Обновление **сохранит** ваш прогресс чтения…» |

### B2. activity (5)

| Ключ | EN (было → стало) | Действие |
|---|---|---|
| `activity.phrase_current_none` | "no streak going now" → "don't have an active streak right now" | ⚠ «У вас сейчас нет активной серии.» |
| `activity.phrase_days_none` | "Each day you read counts here" → "haven't logged a reading day yet" | ⚠ «Вы ещё не отметили ни одного дня чтения.» |
| `activity.phrase_hours_none` | "hours start here" → "haven't logged an hour yet" | ⚠ «Вы ещё не прочитали ни одного часа.» |
| `activity.phrase_streak_ongoing` | "streak is at %1 days" → "streak is %1 days **and counting**" | ⚠ «Ваша серия — %1 дн. и продолжается.» |
| `activity.phrase_streak_ongoing_one` | "streak is at one day" → "one day **and counting**" | ⚠ «Ваша серия — 1 день и продолжается.» |

### B3. annotations (7)

| Ключ | EN (было → стало) | Действие |
|---|---|---|
| `annotations.change_not_saved` | "Could not save…" → "**Couldn't** save your last change…" | ⚠ Обновить формулировку |
| `annotations.export_compression` | "compressed ZIP files" → "saved as **ZIP files**" | ⚠ «Экспорт сохраняется в ZIP-архивах…» |
| `annotations.export_description` | "compressed %2 file" → "%2 **ZIP archive**" | ⚠ «…как ZIP-архив %2?» |
| `annotations.export_replace_description` | similar | ⚠ Обновить |
| `annotations.load_failed` | "could not be read" → "**Couldn't load**…" | ⚠ Обновить |
| `annotations.note_save_failed` | "Could not save" → "Couldn't save…but your text is **still here**" | ⚠ Обновить |
| `annotations.save_failed` | "Could not save" → "Couldn't save…**text remains selected**" | ⚠ Обновить |

### B4. bookmarks (3)

| Ключ | EN (было → стало) | Действие |
|---|---|---|
| `bookmarks.custom_errors_limit` | "were not checked" → "**weren't** checked" | проверка (косметика по сути) |
| `bookmarks.custom_help_kobo` | "custom-pins/" → "**userdata/**custom-pins/" | ⚠ Обновить путь: `.adds/kobalt/userdata/custom-pins/` |
| `bookmarks.load_failed` | "could not be read" → "**Couldn't load**…" | ⚠ Обновить |

### B5. buttons / components (2)

| Ключ | EN (было → стало) | Действие |
|---|---|---|
| `buttons.navigation_hint` | "keep their usual button directions" → "**won't change**" | ⚠ Обновить |
| `components.bluetooth_enabled` | "Bluetooth enabled" → "Bluetooth **on, no device connected**" | ⚠ «Bluetooth включён, устройство не подключено» |

### B6. debug (5)

| Ключ | EN (было → стало) | Действие |
|---|---|---|
| `debug.clear_caches_confirm_description` | "The book closes" → "**This will close** the book" | ⚠ Обновить |
| `debug.clear_caches_description` | "Remove the parsed copies" → "**Clears** cached layouts…" | ⚠ Обновить |
| `debug.detailed_diagnostics_description` | "Write timings" → "**Logs** timings" | ⚠ Обновить |
| `debug.evict_cache_confirm_description` | similar | ⚠ Обновить |
| `debug.evict_cache_description` | "Remove the parsed copy" → "**Clears** the cached layout" | ⚠ Обновить |

### B7. features (7)

| Ключ | EN (было → стало) | Действие |
|---|---|---|
| `features.activity_description` | "Reading history continues" → "**Kobalt will still track**" | ⚠ Обновить |
| `features.annotations_description` | "Saved highlights are kept" → "**Any highlights** are kept" | ⚠ Обновить |
| `features.bookmarks_description` | "Saved bookmarks are kept" → "**No** bookmarks are lost" | ⚠ Обновить |
| `features.kosync_description` | "Stops KOSync" → "**Turns off** KOSync…**without signing you out**" | ⚠ Обновить |
| `features.navigate_description` | "If it is your default" → "If **Navigate Mode** is your default" | ⚠ Обновить |
| `features.stats_description` | reworded | ⚠ Проверить |
| `features.words_description` | reworded | ⚠ Проверить |

### B8. header_footer (2)

| Ключ | EN (было → стало) | Действие |
|---|---|---|
| `header_footer.field_description.book_status` | reworded | ⚠ Проверить |
| `header_footer.replace_custom_detail` | "replaces the layout" → "**will replace** your saved Custom layout" | ⚠ Обновить |

### B9. kosync (18) — крупные переформулировки

Все 18 строк KOSync переформулированы (более дружеложный тон, чёткие
сообщения об ошибках). Каждая требует обновления русского перевода.
Ключевые: `kosync.connection_timeout`, `kosync.forbidden`, `kosync.http_error`,
`kosync.interrupted`, `kosync.invalid_response`, `kosync.invalid_server`,
`kosync.kept_local`, `kosync.logout_description`, `kosync.manual_prompt_description`,
`kosync.position_error`, `kosync.reader_timeout`, `kosync.redirect_error`,
`kosync.response_too_large`, `kosync.route_error`, `kosync.timeout_error`,
`kosync.tls_error`, `kosync.kobo_cloud`, `kosync.storage_error`.

### B10. library (4), recovery (3), search_panel (3), sleep (2), stats (1), sync (1), text_presets (2), reader (6), marks (2), light_panel (1)

Все переформулированы — требуют обновления русского перевода по тому же
принципу: дружеложный тон, прямые формулировки, сохранение технической
точности.

### B11. settings (54) — крупнейшая группа

Наиболее значимые для FB2/ридера:

| Ключ | Изменение | Действие |
|---|---|---|
| `settings.rendering_hybrid_description` | "Open fast, then prepare…" → "**Opens** fast, then **lays out** the rest…" | ⚠ Обновить (прямо связано с FB2 Hybrid) |
| `settings.rendering_fast_description` | "Lay out only the chapter…" → "**Only lays out** the current chapter…" | ⚠ Обновить |
| `settings.rendering_accurate_description` | "Lay out the whole book first" → "**Lays out** the whole book before opening" | ⚠ Обновить |
| `settings.normalization_margins_description` | "Use the margins set in Layout" → "**Ignores** the publisher's page margins" | ⚠ Обновить (важно для FB2) |
| `settings.normalization_text_colors_description` | "Use black text" → "**Uses** black text…and **removes** publisher backgrounds" | ⚠ Обновить |
| `settings.inpage_footnotes_description` | "Show recognized notes" → "**Shows** footnotes at the bottom…" | ⚠ Обновить (FB2 notes) |
| `settings.dictionary_font` | "Dictionary font" → "**Font**" | ⚠ Обновить (укоротилось) |
| `settings.dictionary_font_size` | "Dictionary font size" → "**Font size**" | ⚠ Обновить |
| `settings.header_footer_font` | "Header & footer UI typeface" → "**UI Typeface**" | ⚠ Обновить |
| `settings.icon_colors` | "Icon Color" → "**Accent Color**" | ⚠ «Акцентный цвет» |
| `settings.primary_typography` | "Primary typography" → "**Main UI Typography**" | ⚠ «Основная типографика интерфейса» |
| `settings.secondary_typography` | "Secondary typography" → "**Header and Footer**" | ⚠ «Колонтитулы» |
| `settings.section_*` (12) | Title Case для заголовков разделов | ⚠ Обновить регистр |
| остальные (search_panel tap_zones, vertical_spacing, word_spacing…) | переформулированы | ⚠ Проверить |

---

## Часть C. Косметические изменения (26) — перевод не требует обновления

26 строк изменили только `...`→`…` или `’`→`'`. Существующий русский перевод
остаётся корректным. Примеры: `about.update_download`, `closing.*`, `finish.*`,
`chapter_contents.no_printed_pages`, `kosync.native_sync`, `kosync.opening_description`.

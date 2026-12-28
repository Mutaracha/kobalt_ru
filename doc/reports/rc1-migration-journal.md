# Переход на RC1: журнал переноса (28.12.2026)

> **Исторический журнал.** Для текущего статуса, hashes и команд используйте
> [`platforms/rc1/series.json`](../../platforms/rc1/series.json),
> [AGENTS-rc1.md](../../AGENTS-rc1.md) и
> `platforms/rc1/verify_series.py`. Ниже могут быть устаревшие статусы (в т.ч.
> `030`), hashes и сведения об отсутствующих CI-линиях; не копируйте их в текущую
> работу. Beta 12 — только историческое основание миграции.

**Цель.** Перенести на `v1.0-RC.1` (`8fe1ec9f…`) всё, что не относится к FB2,
и зафиксировать состояние FB2, чтобы наработки не потерялись и перешли в
контейнерную модель ([`fb2-chapter-cache.md`](fb2-chapter-cache.md)).
План и измеренный дрейф — [`rc1-migration-plan.md`](rc1-migration-plan.md),
[`platforms/rc1/migration.json`](../../platforms/rc1/migration.json).

## 1. Итог

| Слой RC1 | Из beta 12 | Статус | Проверка |
|---|---|---|---|
| `010-ru-localization` | 010 | **prepared** | применяется к чистому RC1 |
| `020-build-integration` | 060 | **prepared** | применяется поверх 010 |
| `030-reader-ui` | 030 | planned | 37 файлов / 92 конфликтных участка — инвентарь ниже |
| `040…070-fb2-*` | 020/040/050/070 | planned | не переносятся: FB2 идёт в контейнерную модель |

Нумерация профиля RC1 своя (совпадает с beta 12 только для 010). Порядок
слоёв проверен `load_series`: prepared-префикс + planned-суффикс.

**Чего проверка не даёт.** В окружении нет Qt/CMake-тулчейна, поэтому
«проверено» означает: патчи применяются к чистому дереву RC1 без конфликтов и
дерево остаётся консистентным по путям/включениям (проверено скриптом).
**Компиляция не проверялась** — это делает только CI-линия `rc1`
(её ещё нет; добавляется, когда 030 будет перенесён, чтобы не гонять заведомо
красную линию).

## 2. Слой 010 — RU-локализация

Перенос: 29 переездов путей, 1 исключение (`ui/controls/rows.cpp` — RC1
разложил `rows.cpp` на `ui/controls/rows/*`), 3 конфликта разрешены вручную:

| Файл | Решение |
|---|---|
| `src/assets/font_catalog.cpp` | оставлены оба include: `font_discovery.h` (форк) и `support/strings.h` (RC1) |
| `src/settings/text_presets.cpp` | единицы RC1 (`quarterPoints`, `extraQuarterPointKey`) + локальные шрифтовые обёртки форка (`localeReadingFamily`, `localeDefaultFontFace`, `localeBookishFontFace`) |
| `src/support/strings.h` | `struct Entry` из RC1 + сгенерированная таблица форка (`detail::englishTable`, `kobalt_strings.inc`) |

## 3. Слой 020 — сборочная интеграция (beta12-слой 060)

| Файл | Решение |
|---|---|
| `assets/CMakeLists.txt` | API RC1 `kobalt_add_strings` для `en.strings` **и** `ru.strings` + `kobalt_check_string_parity` |
| `cmake/shared-inputs.cmake` | оставлен RC1 (CONFIGURE_DEPENDS на `html5.css`); чтение `fb2.css` не переносится — это FB2-слой |
| `src/support/CMakeLists.txt` | объединение: `debug_language.cpp locale.cpp` (форк) + `strings.cpp` и `add_dependencies(kobalt_support kobalt-strings)` |
| `src/hosts/kobo/update/download.cpp` | блок `KOBALT_FORK_DISABLE_UPSTREAM_UPDATES` + `trial`-логика RC1 (оба) |
| `src/publication/CMakeLists.txt` | FB2-источники (`fb2_binary_*`, `publication_fb2`) **убраны** — они в FB2-слоях |
| `tests/integration/lifecycle/{annotations,appearance}.cpp` | удалены `fb2NotePopupRoundTrip`, `fb2ComicsPreviewRoundTrip` (нужен FB2/комикс-код) |
| `tests/integration/lifecycle/{opening,search}.cpp` | RC1 уже имеет файлы с этими именами — оставлена версия RC1, добавления форка не перенесены |
| `tests/areas.cmake`, `tests/regressions.cmake` | списки RC1 + только `hosts/kobo/fork_update_guard` (файл добавлен этим слоем); FB2/комикс-имена не добавлялись |

## 4. Слой 030 — reader UI: инвентарь для переноса

Механическое слияние сделано (3-way по файлам), но 37 файлов конфликтуют
семантически: RC1 переписал сам ридер. Ниже — точный список, по нему перенос
делается за один проход.

| Файл beta 12 | Путь в RC1 | +/− | Конфликтов |
|---|---|---:|---:|
| `src/app/reader/window/reader_refresh.cpp` | — | +77/−10 | 10 |
| `src/app/reader/window/reader_settings.cpp` | — | +23/−10 | 8 |
| `src/app/reader/window/reader_build.cpp` | — | +53/−7 | 7 |
| `src/app/reader/views/navigation.cpp` | `src/app/reader/navigation/navigation.cpp` | +34/−50 | 6 |
| `src/app/reader/window/reader_p.h` | — | +24/−0 | 6 |
| `src/app/reader/window/reader.cpp` | — | +12/−5 | 5 |
| `src/app/reader/window/reader_annotations.cpp` | — | +22/−5 | 4 |
| `src/ui/controls/highlight_palette.h` | `src/ui/controls/highlights/highlight_palette.h` | +37/−23 | 4 |
| `src/app/reader/panels/choice_screen.cpp` | — | +4/−3 | 3 |
| `src/app/reader/panels/stats_cell.h` | `src/app/reader/activity/stats_cell.h` | +49/−36 | 3 |
| `src/app/about/about_page.cpp` | — | +3/−1 | 2 |
| `src/app/reader/panels/choice_screen.h` | — | +3/−2 | 2 |
| `src/app/reader/settings/debug_page.cpp` | `src/app/reader/settings/pages/debug_page.cpp` | +13/−0 | 2 |
| `src/app/reader/settings/settings_panel.cpp` | — | +8/−4 | 2 |
| `src/app/reader/views/navigation.h` | `src/app/reader/navigation/navigation.h` | +9/−1 | 2 |
| `src/hosts/kobo/common/reader_opening.cpp` | — | +8/−2 | 2 |
| `src/hosts/standalone/reader.cpp` | `src/app/reader/window/reader.cpp` | +6/−1 | 2 |
| `src/settings/features.h` | — | +5/−2 | 2 |
| `src/ui/controls/icons.cpp` | — | +14/−2 | 2 |
| `assets/en.strings` | — | +88/−3 | 1 |
| `src/app/library/library_view.cpp` | — | +3/−3 | 1 |
| `src/app/reader/controllers/navigation_controller.cpp` | `src/app/reader/navigation/navigation_controller.cpp` | +74/−9 | 1 |
| `src/app/reader/controllers/sleep_controller.h` | `src/app/reader/sleep/sleep_controller.h` | +3/−0 | 1 |
| `src/app/reader/interface.cpp` | — | +7/−0 | 1 |
| `src/app/reader/panels/activity_view.cpp` | `src/app/reader/activity/activity_view.cpp` | +12/−12 | 1 |
| `src/app/reader/panels/chapter_contents.cpp` | `src/app/reader/navigation/chapter_contents.cpp` | +9/−7 | 1 |
| `src/app/reader/panels/chapter_graph.cpp` | `src/app/reader/navigation/chapter_graph.cpp` | +4/−1 | 1 |
| `src/app/reader/settings/appearance_panel.cpp` | — | +10/−0 | 1 |
| `src/app/reader/views/navigation_zen.cpp` | `src/app/reader/navigation/navigation_zen.cpp` | +2/−0 | 1 |
| `src/app/reader/views/opening.cpp` | `src/app/reader/window/opening.cpp` | +6/−4 | 1 |
| `src/app/reader/window/reader_dialogs.cpp` | — | +3/−3 | 1 |
| `src/hosts/kobo/common/native_lifecycle.cpp` | — | +50/−1 | 1 |
| `src/hosts/kobo/common/native_lifecycle.h` | — | +1/−0 | 1 |
| `src/model/appearance.h` | — | +2/−1 | 1 |
| `src/settings/preferences.cpp` | — | +4/−0 | 1 |
| `tests/unit/hosts/kobo/native_lifecycle.cpp` | — | +43/−0 | 1 |
| `tests/unit/reading/appearance_settings.cpp` | — | +172/−1 | 1 |

**Слилось без конфликтов (34):** `annotations.css`, `appearance_controller.cpp`, `navigation_controller.h`, `sleep_controller.cpp`, `text_presets_controller.cpp`, `activity_calendar.cpp`, `activity_style.cpp`, `activity_style.h`, `search_panel.cpp`, `search_panel.h`, `appearance_panel.h`, `button_controls.cpp`, `debug_page.h`, `interface_style.h`, `style_illustrations.cpp`, `reading_page.cpp`, `reading_page.h`, `sleep_design_style.cpp`, `sleep_designs.cpp`, `sleep_screen.cpp`, `sleep_screen.h`, `engine_activity.h`, `home_sleep_screen.cpp`, `standby_input.cpp`, `standby_input.h`, `appearance_settings.cpp`, `typography.h`, `annotation_export.cpp`, `build_info.h.in`, `icons.h`, `kobo_power_screen.cpp`, `nickel_book_menu.cpp`, `text_presets.cpp`, `diagnostics.cpp`

**Новые файлы форка (13):** `src/app/about/fork_about.cpp`, `src/app/about/fork_about.h`, `src/app/reader/views/fork_navigation.cpp`, `src/app/reader/views/fork_navigation.h`, `src/app/reader/views/sleep_letter_text.h`, `src/app/reader/views/sleep_ribbon_text.cpp`, `src/app/reader/window/fork_reader_actions.cpp`, `src/reading/menu_status.h`, `src/ui/controls/fork_icon_geometry.cpp`, `src/ui/controls/fork_icon_geometry.h`, `src/ui/controls/return_title_text.h`, `tests/unit/ui/fork_presentation.cpp`, `tests/unit/ui/reader_controls.cpp`

**Файлы, которых в RC1 больше нет (7):** `src/app/reader/controllers/host_lifecycle_controller.cpp`, `src/app/reader/panels/activity_charts.cpp`, `src/ui/controls/buttons.cpp`, `src/ui/controls/buttons.h`, `src/ui/controls/options.cpp`, `src/ui/controls/options.h`, `src/ui/controls/panels.cpp`

**Порядок переноса 030 (предлагаемый).**

1. `window/reader_refresh.cpp`, `window/reader_settings.cpp`,
   `window/reader_build.cpp`, `window/reader_p.h`, `window/reader.cpp`,
   `window/reader_annotations.cpp` — ядро форковых действий; от них зависят
   остальные файлы.
2. `navigation/navigation.cpp|.h`, `navigation/navigation_controller.cpp`,
   `navigation/chapter_*.cpp` — новая раскладка RC1; здесь наши 34/50 строк
   замены против 50 удалённых у RC1.
3. `activity/stats_cell.h`, `activity/activity_view.cpp`, `panels/choice_screen.*`.
4. `settings/*`, `ui/controls/{icons.cpp,highlight_palette.h}`, `model/appearance.h`,
   `settings/features.h`, `preferences.cpp`.
5. Тесты: `tests/unit/reading/appearance_settings.cpp` (+172) и
   `tests/unit/hosts/kobo/native_lifecycle.cpp` (+43).

**Что уже готово к переносу:** 34 файла сливаются без конфликтов и 13 новых
файлов форка (`fork_navigation`, `sleep_letter_text`, `sleep_ribbon_text`,
`fork_reader_actions`, `menu_status.h`, `fork_icon_geometry`, `return_title_text.h`,
`fork_about`, тесты `fork_presentation`, `reader_controls`). Их пути надо
переложить в новую раскладку (`views/fork_navigation.*` → `navigation/`,
`sleep_*` → `sleep/`).

## 5. Как проверять (когда появится CI-линия rc1)

```bash
# экспорт RC1 + два слоя
python3 scripts/prepare_source.py --version rc1      # build/source-rc1
# применимость серии (проба)
python3 platforms/rc1/audit.py --output build/rc1-audit
# тесты форка и пакет — только в CI: тулчейна в песочнице нет
```

Гейты для линии `rc1`: конфигурация CMake → сборка `desktop` →
`kobalt-fb2-*`-тесты не входят (FB2 вне профиля) → пакет qt5 → прогон на
устройстве по тому же чеклисту, что beta 12.

### 5.1 Сверка включений (что поймала проверка)

После механического переноса пути включений пришлось поправить вручную — RC1
разложил заголовки по новым местам:

| Было (beta 12) | Стало (RC1) | Где |
|---|---|---|
| `ui/dialogs/modals.h` | `ui/dialogs/modal_overlay.h` + `ui/dialogs/modal_action.h` | `debug_language_dialog.cpp` |
| `ui/dialogs/modals.h` | `ui/dialogs/choice_sheet.h` | `tests/unit/support/debug_language_ui.cpp` |
| `ui/controls/options.h` | `ui/controls/options/radio_list.h` / `described_option.h` | `debug_language_dialog.cpp`, `debug_language_ui.cpp`, `ru_control_ui.cpp` |
| `app/reader/panels/stats_cell.h` | `app/reader/activity/stats_cell.h` | `tests/unit/ui/ru_control_ui.cpp` |
| `app/reader/views/sleep_screen.h` | `app/reader/sleep/sleep_screen.h` | `tests/unit/ui/ru_control_ui.cpp` |
| `reading/text_presets.h` | `settings/text_presets.h` | `tests/unit/ui/ru_control_ui.cpp` |
| `reading/menu_status.h` | — (файл принадлежит слою 030) | `tests/unit/ui/ru_control_ui.cpp`: включение снято |

Это же показывает межслойную зависимость: слой 010 создаёт тесты, которые
ссылаются на файлы слоя 030 (`menu_status.h`). При переносе 030 включение надо
вернуть.

Проверка включений: скрипт обходит всё дерево после применения обоих слоёв и
ищет `#include "…"`, который не разрешается ни относительно файла, ни по корням
`src/`, `tests/`. Висячих не осталось (единственное совпадение —
`crengine/src/rtfimp.cpp -> ../include/crlog.h`, ложное срабатывание на `..`).

## 6. Слой 030 (UI читалки): как он лёг на RC1

`platforms/rc1/patches/030-reader-ui.patch`, 207 543 байта, sha256
`c692449546d1f85ec6c9d5f3c580abb2701951fa583976f0608f007d97cd9a37`.
Применяется поверх 010+020; висячих `#include` нет, `git apply --check` в CI
(линия `rc1.yml`) и локально зелёный.

Слияние делалось на стенде с 3-way базой `beta12 → rc1 → l010 → l020`, поэтому
конфликты разрешались по git-семантике, а не «на глаз». Из 92 хунков 36 путей
конфликтовали; 23 блока закрыты автоматически (объединение включений, случай
«наши строки — подмножество их строк»), 55 блоков — вручную.

Правило ручного разрешения: **структура RC1 + фичи форка**. То есть берётся
новая архитектура RC1 (`appearanceEdit->` указатель, `ToolbarComposition::
prepareAction`, `settingsEdit.bookPatch`, `AppearancePanel::syncTypography`),
а поверх неё переносятся форковые поведения: `refreshPhase(...)` в
`reader_refresh`, блок комикс-черновика, zen-toolbar, `setChapterPages`
(страницы глав с флагом `pending`), `wholeBookCounting`, форковые `fork_*`
файлы. Старые форковые реализации тех же мест (ручная сборка JSON настроек,
ручная расстановка стилей тулбара, `ui::setLook` вместо `prepareAction`)
не переносились — их заменил код RC1.

### 6.1 Что осталось на стороне RC1 (список отброшенных форковых строк)

Файл, число блоков и первая строка форковой стороны — чтобы при приёмке можно
было вернуться точечно:

| Файл | Блоков | Первая отброшенная строка форка |
|---|---|---|
| `src/app/reader/window/reader_refresh.cpp` | 7 | // Zen mode moves Search, Annotate and Bookmarks to the bottom tabs. |
| `src/app/reader/navigation/navigation.cpp` | 5 | const int inset = qMax(clock->geometry().right() + 1 + gap, toolbar->width() - |
| `src/app/reader/window/reader_settings.cpp` | 4 | const auto *draft = |
| `src/app/reader/window/reader_annotations.cpp` | 3 | actions.append( |
| `src/app/reader/window/reader_build.cpp` | 3 | const auto &appearance = *controls; |
| `src/app/reader/window/reader_p.h` | 3 | // Hybrid counts the real pages in the background. Until the whole book |
| `src/app/reader/activity/stats_cell.h` | 2 | void arrange() |
| `src/app/reader/navigation/navigation.h` | 2 | QPushButton *formattingWarning; |
| `src/app/reader/panels/choice_screen.h` | 2 | void setChapterPages(const QVector<int> &pages, bool pending); |
| `src/app/reader/settings/settings_panel.cpp` | 2 | auto look = ui::looks::font(list ? int(chrome::labelText) : qMax(1, qRound(int |
| `src/settings/features.h` | 2 | DarkMode, |
| `src/ui/controls/highlights/highlight_palette.h` | 2 | HighlightPalette(const QString &selected, std::function<void(QString)> changed |
| `assets/en.strings` | 1 | "library.count_one" = "%1 book"; |
| `src/app/about/about_page.cpp` | 1 | const QString revision = |
| `src/app/reader/activity/activity_view.cpp` | 1 | namespace { |
| `src/app/reader/navigation/chapter_contents.cpp` | 1 | void ChapterContents::setPages(const QVector<int> &pages, bool pending) |
| `src/app/reader/navigation/navigation_zen.cpp` | 1 | if (statusToggle) |
| `src/app/reader/panels/choice_screen.cpp` | 1 | void ChoiceScreen::setChapterPages(const QVector<int> &pages, bool pending) |
| `src/app/reader/settings/appearance_panel.cpp` | 1 | spacingSlider = |
| `src/app/reader/sleep/sleep_controller.h` | 1 | // Cover mode with an available cover image: persist only the clean cover |
| `src/app/reader/window/opening.cpp` | 1 | // A pressed-paper track and an ink bar. The width truncates, as the bar that |
| `src/app/reader/window/reader.cpp` | 1 | saved = imported.object; |
| `src/app/reader/window/reader_dialogs.cpp` | 1 | const QPointer<ui::ModalOverlay> pending(dialog); |
| `src/hosts/kobo/common/native_lifecycle.cpp` | 1 | recordSuspendDecision(reason, !reason); |
| `src/hosts/kobo/common/native_lifecycle.h` | 1 | static void recordSuspendDecision(const char *reason, bool allowed); |
| `src/hosts/kobo/common/reader_opening.cpp` | 1 | // The comics flag is per-book; readingViewport needs it to keep the |
| `src/model/appearance.h` | 1 | inline constexpr std::array<const char *, 45> keys{ comicsModeKey, "line_spaci |
| `src/ui/controls/icons.cpp` | 1 | if (!hasConfiguredIcon) |
| `tests/unit/hosts/kobo/native_lifecycle.cpp` | 1 | // The whole-book count runs inside engine jobs. A job that spans the |
| `tests/unit/reading/appearance_settings.cpp` | 1 | require(appearance::keys.size() == 45, "The appearance keys changed without th |
| `src/app/library/library_view.cpp` | 0 |  |
| `src/app/reader/interface.cpp` | 0 |  |
| `src/app/reader/navigation/chapter_graph.cpp` | 0 |  |
| `src/app/reader/navigation/navigation_controller.cpp` | 0 |  |
| `src/app/reader/settings/pages/debug_page.cpp` | 0 |  |
| `src/settings/preferences.cpp` | 0 |  |

Два места стоит проверить глазами при приёмке UI:

- `src/app/reader/navigation/navigation.cpp` — форк стилизовал дополнительные
  ячейки (`formattingWarning`, `memoryLimitWarning`, `search`, `sync`,
  `statusToggle`, `darkTheme`, `comics`) и центрировал подпись сессии
  симметрично; осталась композиция RC1. Если в RC1-сборке этих ячеек нет —
  это ожидаемо, но zen-раскладку форка надо вернуть отдельным проходом.
- `src/app/reader/window/reader_settings.cpp` — форк собирал настройки вручную
  (`settings["default_font_face"] = …`); RC1 делает это через
  `settingsEdit.bookPatch(...)`. Функционально эквивалентно, но форковые ключи
  (`dictionary_*`, `columns`, `column_spacing_percent`) теперь задаёт RC1 —
  сверить, что все они есть в его `bookPatch`.

## 7. Тесты после переноса

Сверка реестров, а не «компилируется»:

1. Все тестовые пути, которые трогает серия beta12 (47 файлов), проверены на
   наличие в кандидате «RC1 + 010 + 020 + 030»: 37 на месте. Остальные 10 —
   ровно FB2/комикс-слой beta12 `020-fb2-engine-core`: `fb2_engine.cpp`,
   `fb2_chapters.cpp`, `fb2_binary_index.cpp`, `fb2_cache_session.cpp`,
   `font_checksum.cpp`, `format_semantics.cpp`, `comics.cpp`,
   `comics_layout.cpp`, `comics_ui.cpp`, `publisher_capability_fixture.h`.
   FB2-файлы не переносятся по решению, комиксы — см. §8.
2. Тесты, удалённые/перемещённые *базой* (не миграцией): RC1 разложил
   `tests/unit/ui/acknowledgments.cpp` → `tests/unit/app/about/`,
   `kosync_ui.cpp` → `tests/unit/app/reader/settings/`, а раннеры
   `tests/integration/desktop/standalone.cpp` / `tests/pewter/standalone_tab.cpp`
   заменил на `library_actions.cpp` / `library_tab.cpp`. Всё это есть в
   кандидате под новыми путями.
3. Форковые тестовые файлы слоя 030 на месте: `tests/unit/ui/
   fork_presentation.cpp`, `reader_controls.cpp`,
   `tests/unit/reading/appearance_settings.cpp` (+ перенесённые кейсы),
   `tests/unit/hosts/kobo/native_lifecycle.cpp`, `tests/integration/sleep/
   kobo_power_screen.cpp`, `tests/unit/support/diagnostics.cpp`.
4. Контрактный тест числа ключей оформления: в форке `appearance::keys` было 45
   записей (первая — `comicsModeKey`), в RC1 — 48 без комиксов. После слияния
   `keys` = 48 (RC1), поэтому оставлена проверка `== 48`; ключ комиксов вернётся
   вместе со слоем комиксов (§8) и число станет 49 — тест придётся обновить
   вместе с ним.
5. Прогон — CI, линия `rc1-desktop.yml`: собирается весь `ctest`
   (`--no-tests=error`), то есть реестр тестов проверяется целиком, а не
   выборочно; `rc1-build.yml` дополнительно собирает qt5-пакет и
   `check-package`.

## 8. Комиксы для EPUB: почему это отдельный слой

Проверка базы: **в RC1 комиксов нет вообще** (`grep -ri comics src/` → 0
совпадений). Вся комикс-функциональность — форковая, и лежит она не в 030, а в
FB2-слое beta12 `020-fb2-engine-core` (файлы новые, к FB2 не относятся):

| Файл (beta12 → RC1) | Строк | Назначение |
|---|---|---|
| `src/engine/blaze/adapter/column_view_comics.cpp` | 123 | колонки/разворот для комикс-страниц |
| `src/engine/blaze/adapter/engine_document_comics.cpp` | 165 | документ: комикс-страницы, зум, кроп |
| `src/engine/blaze/adapter/reader_comics.{h,cpp}` | 22 + 122 | интеграция в читалку |
| `tests/unit/engine/comics.cpp` | 426 | движок комиксов (EPUB) |
| `tests/unit/engine/comics_layout.cpp` | 84 | раскладка |
| `tests/unit/ui/comics_ui.cpp` | 43 | UI-переключатель |
| `tests/support/publisher_capability_fixture.h` | 29 | фикстура возможностей публикации |

Итого ≈ 1 014 добавленных строк + точки интеграции: ключ `comicsModeKey` в
`appearance::keys` (было 45 записей), `page->comicsMode`, чекбокс
`rrComicsReadingMode`, комикс-черновик в `reader_refresh`, регистрация в
`cmake` движка и тестовых реестрах.

Поэтому комиксы нельзя «дописать в 030» одной строкой: это самостоятельный
слой, который переносится сразу после 030 и **не** относится к FB2-исключению
(явное указание заказчика). В `series.json` он заведён как
`040-comics-epub` (planned), FB2-слои сдвинуты на 050–080. Порядок применения:
010 → 020 → 030 → 040(комиксы) → FB2.

## 9. Первый прогон CI: что нашлось и что исправлено

Линии добавлены (`rc1.yml`, `rc1-build.yml`, `rc1-desktop.yml`), аудит-линия
зелёная с первого раза. Сборочные линии прошли configure и дошли до компиляции,
после чего выдали серию настоящих дефектов миграции — каждый виден как аннотация
`error:` в check-run:

| Что | Причина | Исправление (слой) |
|---|---|---|
| `Kobalt versioning requires a Git checkout or source-info.json` | экспорт не git-репозиторий | `prepare_candidate.py` пишет `source-info.json` (версия из `series.json`, buildNumber из `GITHUB_RUN_NUMBER`) |
| `Missing UI string reader.typography` | форковый код ссылается на ключи, которых нет в RC1-таблице | ключи добавлены в `en.strings` (значения из таблицы beta12) |
| паритет en/ru | RC1 добавил 283 ключа, форк 46 своих | `en` = 2405, `ru` = 2405, слоты `%n` сведены; полный RU-таблица перенесена в 010, 279 переводов и 57 исправлений из вложений применены, `PENDING RU TRANSLATION` убран |
| `Test platform.fork-update-guard has no area label` (FATAL) | RC1 требует метку области для каждого теста | метки для форковых тестов в `tests/areas.cmake` (030) |
| `duplicate target kobalt-strings` | две таблицы строк, одна цель | stamp и цель на таблицу + агрегатная `kobalt-strings` (030) |
| `redefinition of struct strings::Entry` / `entries()` | RC1 объявлял в `strings.h`, 010 — в `string_table.h` | одно объявление, `strings.cpp` — пустой TU (030) |
| `localeDefaultFontFace was not declared` | форковый `reading/locale_font_roles.h` не включён в 6 файлов | явные include (030) |
| `HighlightStyleSample : public Button` не компилируется | RC1 разложил `buttons.h` на `buttons/*` | `ui/controls/buttons/button.h` (030) |
| `bundled_font_data.inc / kobalt_strings_ru.inc: No such file` | генерация таблиц и шрифтов идёт вне configure | обе таблицы пишутся на configure; линии переведены на штатные скрипты RC1 (`tools/ci/native-tests.sh`, `tools/ci/build.sh`), которые готовят шрифтовую таблицу сами |

Вывод по процессу: перенос 030 нельзя принимать по `git apply --check` — RC1
проверяет гораздо больше на configure (строки, метки областей, цели сборки).
Поэтому гейт — зелёные `rc1-build`/`rc1-desktop`, а не «патч применяется».

## 10. Что дальше

1. Перенести `040-comics-epub` (§8): новые файлы + ключ оформления +
   интеграция в `reader_refresh`/панель оформления + тесты, затем пересчитать
   `appearance::keys` (49) и контрактный тест.
2. Добиться зелёного `rc1-build`/`rc1-desktop` и разбирать ошибки компиляции
   030 по отчёту линии (в отчёте печатаются `error:` с контекстом).
3. FB2 — не переносить: реализовать контейнерную модель
   ([`fb2-chapter-cache.md`](fb2-chapter-cache.md)), перенося из
   [`fb2-implementation-inventory.md`](fb2-implementation-inventory.md)
   индекс, слоты, `fb2BinaryContainer`, примечания и телеметрию.

# Переход на RC1: журнал переноса (28.12.2026)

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

## 6. Что дальше

1. Перенести 030 по списку §4 — один проход, с компиляцией в CI.
2. Добавить линии `rc1.yml` / `rc1-build.yml` / `rc1-desktop.yml` (по образцу
   beta12) после зелёного 030.
3. FB2 — не переносить: реализовать контейнерную модель
   ([`fb2-chapter-cache.md`](fb2-chapter-cache.md)), перенося из
   [`fb2-implementation-inventory.md`](fb2-implementation-inventory.md)
   индекс, слоты, `fb2BinaryContainer`, примечания и телеметрию.

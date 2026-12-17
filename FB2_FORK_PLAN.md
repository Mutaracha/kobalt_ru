# kobalt_ru — актуальный план работ

Единственная активная очередь. Решения: [doc/fork-decisions.md](doc/fork-decisions.md).
Исторические pending/blocked вынесены в [срез прежнего плана](doc/archive/beta11-plan-before-device-acceptance.md)
и не являются текущими блокерами.

## Текущий checkpoint

**Серия beta11 готова: 7 патчей (010→070), CI PASS, device-приёмка PASS.**
[Статус серии](doc/reports/beta11-series-status.md).

beta11 upstream `9f74370fb41571bc3a338cf979699077067d9c0d`, patch-only repository;
профили beta10/beta11 закреплены в upstream.lock.json. Серия консолидирована в 7
логических патчей (34 промежуточных → 19 → 7) для поддерживаемости; код идентичен.
931 строк superseded code удалено при объединении (process-local memo, промежуточные
gate/hash состояния). Серия очищена от legacy кода миграций: fingerprint record
сброшен на `KFB2FP01`/"v1", удалён v2 magic, `removeLegacySiblingCaches` и
legacy sha256 path. Все 7 патчей применяются чисто от upstream base.
Последующее обновление документов — не новая сборка.

### Логическое разделение серии (7 патчей)

1. **010-ru-localization** — локализация (RU strings, шрифты, locale)
2. **020-fb2-engine-core** — движок FB2/comics (publication+engine+session)
3. **030-reader-ui** — UI и reader (standby+controls+presentation)
4. **040-fb2-binary-access** — бинарный доступ (reader+checkpoint+index+worker)
5. **050-fb2-gate-telemetry** — gate и телеметрия (fingerprint gate+drift+telemetry)
6. **060-build-integration** — сборка (CMake/packaging/CI)
7. **070-fb2-optimizations** — оптимизации (search+hash+fixes+skip)

Исторические ID (034–072) ниже — журнал разработки; текущие имена в
[`series.json`](platforms/beta11/series.json) и
[`beta11-series-status.md`](doc/reports/beta11-series-status.md).

## Рабочий план

**Утверждён 2026-12-15** (решение — [D16](doc/fork-decisions.md)):
предложения [beta12-fb2-comics-roadmap](doc/reports/beta12-fb2-comics-roadmap.md)
зафиксированы здесь. Порядок: **сначала доработка дефектов**, затем
производительность и комиксы. Каждый пункт — патч → CI → device-гейт там,
где поведение видно пользователю; каждый remedy — отдельный коммит патча с CI.

### Дефекты (сначала)

**Статус очереди (2026-12-16):** пункты 1–8 закрыты по CI (1 — D12 `45afa410`, 2 — D13 `87193802`, 3 — D8+D10 `a08266a3`, 4 — D4 `76548a90`, 5 — D1+D2+D9 `ef68a1d0`, 6 — D3 `6287fc95`, 7 — D5+D6+D11 `f94fb3cf`, 8 — crc32 identity `c7aa20ee`: audit+qt5+desktop зелёные). device-приёмка пунктов 5–6 пройдена (кнопки, счётчик, без крашей); device-гейты 7 (return title) и 8 (шрифты после смены identity) — за пользователем. **Следующий: device-гейт Н1–Н3; Н4 = пункт 9 (замер горячего открытия); затем — производительность FB2 по замерам.**

| № | Пункт | Куда | Приёмка |
|---|---|---|---|
| 1 | **D12** — вернуть beta11-формулу `comicOffset` (hit-test смещён на `viewportWidth/4`) | 020 | CI + device-гейт комикс-tap/selection на развороте (roadmap 2.1) |
| 2 | **D13** — порт гейтов pre-full поиска из 064 (`useWholeBook`/`prepareFullDocument`/`fb2StartupSlice_`) | 020 | CI + lifecycle-тест startup-slice + device-поиск |
| 3 | **D8+D10** — desktop-линия CI beta12 (зеркало beta11.yml) + фикс `fork_update_guard` (`KOBALT_UPDATE_API_URL`, qt5-линковка) + пять lifecycle-тестов с телами | 060, workflows | обе линии CI зелёные, тесты реально выполняются |
| 4 | **D4** — вернуть три guard'а обновления (4 к beta11) | 060 | CI + `fork_update_guard` в новой линии |
| 5 | **D1+D2+D9** — блок создания `statusToggle`/`menuStatusButton` + вызов `restoreForkToolbarActions` (root-cause §6 сверен, см. статус) | 030 | CI ✓ `ef68a1d0` (3 линии); device: статус-переключатель и кнопки — не проводился |
| 6 | **D3** — creation hunks кнопок `darkTheme`/`comics` (prepareToolbar + connects + ctor-копии); гейт root-cause `6e242c9` выполнен (§6 сверена 15.12) | 030 | CI ✓ `6287fc95` (3 линии); device — не проводился |
| 7 | **D5+D6+D11** — return title (выбран вариант beta11: `paintReturnTitle` + `wordmark_pixels`), displayName (5 хунков), `annotationActionsSection` | 030 | CI ✓ (`f94fb3cf`); device (return title) — ожидается |
| 8 | **crc32-остаток** — `kobalt-system-sha256:` → `kobalt-system-crc:` + тест `engine.font-checksum` (020 header+test, 060 регистрация) | 020/060 | CI ✓ (`c7aa20ee`); кэш инвалидируется автоматически (новый префикс = новые ключи); device — ожидается |
| 9 | **Н4** — замер скорости горячего открытия книги (beta12 vs beta11, из device-приёмки 16.12) | замер | до/после по методике AGENTS (новый процесс/инстанс), решение по итогам замера | Замер `54ca6e78` (3 блока, `a1404c0`): тестовая FB2 холодное6949–9203 / горячее4744–5515 мс (β11:4900–5600 /2284–2657); комикс14254; 203MiB: гибрид холод31236 / горячий4970 / точный с позицией48983 (β11 холод62–91 с → быстрее в ~2 раза) |


### Недочеты device-приёмки 16.12 (пункты 7–8 выполнены — это текущая очередь)

Приёмка кнопок (пункты 5–6) прошла: тулбар-кнопки работают, счётчик страниц
переключает состояние, крашей нет. Логи: коммит `833a6655`
(`external/reports/6287fc9/diagnostics.zip`; `state.json`:
`comics_reading_mode: true`).

| № | Недочет | Наблюдение |
|---|---|---|
| Н1 | Смена языка в меню отладки на английский + перезапуск: ридер остаётся русским | root cause: диалог писал в `.adds/kobalt/diagnostics` (старая константа), а Kobo-хост читал `paths.directory + "/diagnostics"` = `userdata/diagnostics` — пути не совпадали; фикс (`ecb1d115`): маркер в `.adds\kobalt` (там же `.lang_en` пользователя), Kobo-хост читает `resolveLocale()` с общей константой, legacy-fallback убран по запросу |
| Н2 | Вкладка «раскладка»: применение режима комиксов не меняет окно предпросмотра | после включения страница перестроится; повторное открытие раскладки и выключение — предпросмотр переключается на новый вид (асимметрия sync) |
| Н3 | Повторное открытие книги в комикс-режиме | проверено диагностикой `8824b3a` (3 открытия: обычный/комиксы/обычный): seed сработал — первый кадр комикса (viewport 1680, `full-flash book-open`), лишнего re-apply нет; второй resize@1613 = открытие панели (strips). Комикс-открытие: load_and_layout 4279 мс (paginate 3966) vs 523–772 мс прозы → материал для Н4/п.9 |
| Н4 | Горячее открытие книги медленнее беты 11 (по ощущениям) | нужен замер до/после |
| Н5 | Холодное открытие в гибридном режиме: до конца расчёта в оглавлении показывались неправильные номера страниц глав (скриншоты) | фикс в 030: `setPages(pages, pending)` — флаг `pending` = гибрид && `book_fraction` && !`whole_book_ready` && !failed && !memory_limited (те же состояния, что «Расчёт…» в шапке); при pending ячейки PAGE пустые (и номер-заглушка в fallback-колонке скрыта), шапка PAGE скрывается как раньше при отсутствии данных; печатные номера (из книги) остаются |

Статус: пункты 7–8 закрыты (`f94fb3cf`, `c7aa20ee`). **Н1 принят на устройстве.** Н3 подтверждён диагностикой (первый кадр комикса, seed работает). Н5 (новый дефект): номера глав в оглавлении до конца расчёта — фикс в 030 (`54ca6e78`, CI ✓×3; пустые ячейки, см. строку Н5). Замер открытия (п.9): тестовая FB2, гибрид — β11 холодное ≈4900–5600 мс / горячее ≈2284–2657 мс, β12 (8824b3a/ecb1d11) холодное 9360/9265 мс, горячее 4933/4750 мс → β12 медленнее ≈×1.9; новый хеш дал −1%/−4%. Н4 → пункт 9 (поиск фазы-виновника: load_and_layout горячего ≈ паритет 469 vs 460–516, разница в других фазах, кандидат: candidate_ms 126 vs 424–517). Прогон устройства на `54ca6e78` (3 блока, `a1404c0`): Н5 подтверждён (в расчёте колонка PAGE пустая), замеры M1–M6 и 203MiB посчитаны (см. п.9). Три недочёта полировки исправлены (`5fcee364`, CI ✓×3): перерисовка строки «режим комиксов» (pressedFill), «0%» в Главах при расчёте, описание строки языка в Debug — фикс в 030. **Приёмка на устройстве пройдена (2026-12-16): переключение comics без перерисовки строки, пустая шапка в Главах при расчёте, описание у языка — принято.**

**Замеры блока 2 (п.9): β12 горячее 4744–5515 мс vs β11 2284–2657; холодное 6949–6968 vs
4900–5595 — причина локализована по логам:** `reader-show` 1517–1653 мс (β11: polish 604 +
show 114 = 718) и цикл resize→refresh-return после первого кадра **1390–1410 мс против 67 мс
в β11**, кандидат +250–350 мс, холодный paginate 1663 vs ~1100 → суммарно ≈+2.2 с. Точный
виновник внутри refresh-окна — следующий шаг (инструментация visible→refresh-return).

**Аномалия точного (блок 3, 203 MiB):** по loading→reading точное 48 983 > гибрид 31 236 ✓
(требование выполняется); «отвергают» только счётчики спиннера first_frame/candidate
(229/230 vs 379/381 мс) — это кадр загрузки, не страница. Попутная аномалия: кандидат
гибрида > точного на той же книге (381 vs 230) + регрессия β11→β12 точного после очистки
кэша 20 353 → 48 983 мс (ll 18 239 → 44 564, ×2.4) — включить в причину.

**Расчёт сразу после первой страницы (правка):** `book_opening_pipeline.cpp` при завершении
открытия: `paginationPending()` → `setBackgroundCounting(true)` — старт расчёта без ожидания
трёх перелистываний (`backgroundCountTurns = 3`) или меню; отмена при смене внешнего вида
сохранена. 020 sha `0d48f096…`; экспорт ✓, unittest PASS:1552, `git diff --check` ✓.
Новые тесты на устройстве — после сборки этого раунда.

**Инструментация окна visible→refresh-return (без новой диагностики — события пишутся в
стандартный events.jsonl):** в `reader_refresh.cpp` фазы `Reader::refresh` (setup/host/frame/
text/image/controls/content/end → события `reader-refresh-phase` с `elapsed_ms`/`total_ms`)
и в `appearance_controller.cpp` разбивка `AppearanceController::resize`
(`appearance-resize-timings`: `session_ms` против `refresh_ms`) — следующий прогон покажет,
какая сторона держит окно 1390–1410 мс. 030 sha `48d64328…`; экспорт ✓, unittest PASS:1552,
`git diff --check` ✓. **Новая проверка:** обычный протокол (блоки 1–3), без нового
диагностического сценария — приходят и приёмка-проверки пункта 3, и фазовые события.

**Регрессия приёма пункта 3 (коммит `afa8a521`, гибрид, холодное и переоткрытие тестовой
книги): расчёт по-прежнему ждёт трёх перелистываний.** Корень найден в коде: первое
кадрирование при показе (`resizeText` → `AppearanceController::resize` → `ReaderSession::resize`)
— это ПЕРВЫЙ sizing сессии (`desiredSize` ещё не задан), но он попадает в hybrid-ветку
отмены (`resetTurnCount` + `setBackgroundCounting(false)`) и убивает расчёт, который выставил
открытый колбэк, — включая счётчик перелистываний, отсюда ровно «три перелистывания».
Фикс (020/050): (1) `ReaderSession::resize` не отменяет расчёт на первом sizing
(`firstSizing = !desiredSize.isValid()`); (2) `Reader::recordOpening` («первая страница на
экране») дозапускает `session->requestPagination()` — идемпотентно, покрывает любой
вариант отмены; (3) события `background-counting` с `reason` = opening/resize/first-page,
чтобы следующий прогон показал всю цепочку. 020 sha `5f01969e…`, 050 sha `afd677df…`;
экспорт FULL STACK ✓, unittest PASS:1552, `git diff --check` ✓.

**Второй корень (логи `1f902fc`, прогон 88d334e2): счёт включался (`background-counting
opening@14.86` и `first-page@16.32`, отмены `resize` НЕТ — первый sizing починен), но сборка
всё равно стартовала только после трёх перелистываний (Full document@19:54:17, через 57 с
покоя после первой страницы).** Причина: единственная цепочка после открытия
(`resumeIdleWork` с джобой открытия) умирала в продолжении (`background-round-skip`
— `current`/generation), а `requestPagination()` при уже включённом счётчике
(`exchange(true)`) возвращается без `resumeIdleWork` — будить было нечем.
Фикс: `ReaderSession::restartPagination()` (сброс в false + `requestPagination()` =
свежая ревизия + wake; отложенный повтор через 700 мс на случай busy/loadingImage),
`recordOpening` зовёт его; диагностика `background-resume-skip` (причины занятости входа)
и `background-round-skip` (engine/current/generation продолжения). 020 sha `8be35787…`,
050 sha `d092eeaa…`; экспорт FULL STACK ✓, unittest PASS:1552, `git diff --check` ✓.

**Откат по решению пользователя (2026-12-16): все доработки расчёта убраны, прежнее
поведение «три перелистывания до старта» восстановлено.** Третий прогон (логи
`events-2.json`, сборка `c895f653`) не дал результата: `background-counting opening` и
`first-page` срабатывали, `background-resume-skip`/`background-round-skip` НЕ срабатывали
(вход и продолжение не блокировались), но за 71 с покоя без перелистываний
`Full document` не стартовал ни разу — точка смерти цепочки осталась вне диагностики,
четвёртая попытка требовала бы новых инструментов. Откачено: колбэк открытия в
`book_opening_pipeline.cpp`, `firstSizing` и события счёта в `reader_session.cpp`,
`restartPagination` (`.h`/`.cpp`) и перезапуск в `recordOpening`, вся диагностика
`background-*`. 020 → `b91119c0…`, 050 → `a0abd91f…` (содержимое = состояние `1ca491d9`;
между `1ca491d9` и `c895f653` эти файлы меняли только три раунда расчёта). Оставлено:
приёмка трёх фиксов полировки и инструментация окна visible→refresh-return
(`reader-refresh-phase`, `appearance-resize-timings`, патч 030) — она к расчёту не
относится и нужна для п.9. Экспорт FULL STACK ✓, `backgroundCountTurns = 3` ✓,
unittest PASS:1552, `git diff --check` ✓.

**Комиксы: обе задержки — открытия и закрытия — устранены (логи `42d2ec4`, причины
доказаны по фазам).** Открытие: `readingViewport` вычитает полосы из размера сессии,
а под комиксами полосы скрыты и `bodySize()` равен экрану — retained-захват видел
`resized` и делал полную перепагинацию (`model_load` 5231–5290 мс), пост-show
`resizeText` запускал вторую (~6.9 с рендер), итог 8440–8530 мс против 2977–3025 в
обычном режиме. Фикс: `readingViewport` возвращает экран при `appearance::comicsModeKey`,
флаг книги накладывается в трёх местах вызова (`reader_opening.cpp`, `reader_coordinator.cpp`
— прелоад обязан совпасть с резалтом, `standalone/reader.cpp`); в `layoutKeys` флаг НЕ
добавлялся — `book_persistence` вырезает layoutKeys из записи и потерял бы его.
Закрытие: `finishExit` ждал `session->busy()`, то есть открытую сессию с рендером
ресайза (`exit-save-ready` 3697/3913 мс против 34/28 мс). Фикс: сброс `openingResult_`
в начале открытия в `book_opening_pipeline.cpp` + `openingComplete()` — выход ждёт только
незавершённое открытие, не рендер; `requestExit` зовёт `cancelBackgroundPagination()`
(`++paginationGeneration`), чтобы фоновая полнодокументная сборка не переживала выход.
Патчи: 030 (interface, host_lifecycle, reader_opening, standalone), 040 (coordinator),
050 (reader.cpp, reader_session.h), 020 (пайплайн). sha: 020 `34dc11f1…`,
030 `62832886…`, 040 `485dc85b…`, 050 `805181a7…`; экспорт FULL STACK ✓ (diff с
эталонным деревом пуст), unittest PASS:1552, `git diff --check` ✓. CI 903c2211: 3/3.

**Причина ×1.3 обычного горячего открытия β12 относительно β11 найдена по фазам
(логи `958f3540` против `42d2ec4`, окно loading→reading: 2194/2050 → 3025/3007/2977).**
Двигатель/раскладка равны (cand 402≈406-414, load_and_layout 469/279≈465-475) —
регрессия целиком в UI-фазе: сборка окна читалки внутри открытия выросла
424-498 → 1513-1552 мс (`reader-shown build_ms`, +~1090): панели теперь строятся
upfront (+718-744, `panel_preparation: upfront`, 8 главных потоков `reader-panel-*`
в каждом открытии; β11 строил их лениво после открытия по таймеру 2 с покоя),
меню 17→447 (+430), тулбар 70→200 (+130), нижние кнопки +37; минусы: overlays
−115, reading_page −69. Частично компенсируется удалением отдельного
`reader-polish` (623 мс) — фаза polish+show 739→411; плюс хвост
first-paints→reading +80 и статус −40. Итог: +1090 −328 −40 +80 +17 ≈ +818 ≈ +831 ✓.
Варианты исправления UI (не реализованы): вернуть отложенный build панелей/меню
(как `Reader::preparePanels` в β11) или строить их после статуса `reading`.
**Решение пользователя (17.12): метод открытия UI (панели upfront, меню, тулбар)
НЕ менять** — ×1.3 горячего открытия принимается как есть; все дальнейшие
доработки по плану — только движок (п.9/1.2/1.4, остаток 1.1 CRC).

**Приёмка `903c221` на устройстве (логи `b649aa8`): оба комикс-фикса подтверждены.**
Комикс-открытия 3053/3065/3065 мс = обычные 3023/3074 (было 8440–8530), `model_load`
113–150 мс (был 5231–5290), retained-hit ✓; все закрытия (включая комикс)
`exit-save-ready` +23…+42 мс (было 3697/3913). Сравнение β11 (комплект `b46a8fd`,
тот же файл): EPUB «Кокаиновые короли» cold 10307→12481 (+21%), hot 2180→3032/3013
(+39% — та же причина build +1137), закрытие 1588–1730→2272–2701; «Техногенные»
(I1↔I5, transferred 501999 идентичен) — по вердиктам run115–118 (тот же файл
212896551 Б): полный холод у β11 57.4–70.3 с (binidx-сборка 31.5 с + полная модель
25.5 с + dir/SHA 0–12.3 с), после очистки 57.4–67.7 с; у β12 первый холод 29.3 с
(dir 1 мс — 12-секундный dir/SHA убран, binidx 23.2 с, slice-модель 3.1 с), после
очистки 50.9 с (binidx 23.0 + полная модель 22.9) — холод в β12 НЕ хуже, а быстрее;
hot 2233–2870→2912–3016 (+~20% — та же UI-build причина; числа 0.16–0.46 с из
run115–118 — это engine-total/preload-resume, не окно открытия); 118-1-HYBRID-B3 cold 5397 сопоставим с β11-гибридами 4590–5223, обычный hot
3023/3074 против β11 2050–2245 = ×1.35–1.4. Наблюдение на доработку: холодный
`build_toolbar` в β12 = 1.9–2.2 с (β11 ≈ 70 мс).

### После дефектов — производительность и комиксы

| № | Пункт | Приёмка |
|---|---|---|
| 9 | FB2 perf по измерениям (roadmap 1.2/1.4): работа по доминирующей фазе opening-phases/index, буферы и кэши; prefix tuning/saved-middle — не вслепую, только по измерению или запросу | замеры фаз на тех же книгах, RSS/бюджеты, регрессионные тесты кэша |
| 10 | Комиксы по цепочке: device-гейт D12 (2.1) → кэш композита разворота (2.2) → spread decode (2.3) → тап-геометрия (2.4) — каждый пункт по предварительному измерению | device-гейт; paint/FPS и память не хуже базы |

**Вне плана** (только по отдельному запросу): UX-фичи 2.5, фаза 3
(словарь/CSS/TOC), corpus/stress-матрица; EPUB — upstream ownership,
Qt6 — one-off, переводы — по approval workflow.

## Beta12: ре-target и кодовая верификация

**Статус:** серия beta12 (7 патчей 010→070, `platforms/beta12/series.json`)
retargeted на upstream `288a2bdb…`, все `ready`, SHA-256 16/16 OK. CI зелёный:
`8419a4c` (qt5-сборка 49412354817 + audit-gate 49412354796). Кодовая
верификация против протестированной серии beta11 выполнена (line-parity 33
файла, 0 residual): отчёт —
[beta12-fork-verification](doc/reports/beta12-fork-verification.md).
**13 открытых findings (D1–D13)**, включая два новых по итогам triage:
D12 — формула `comicOffset` в 020 упрощена при retarget (hit-testing
комикс-разворотов смещён на `viewportWidth/4`, рендер корректен) и D13 —
поисковые гейты 070 не перенесены (whole-book поиск во время startup slice
молча ищет по срезу). Остальные: D1–D3 (statusToggle/menuStatusButton/
darkTheme+comics не созданы), D4 (guard'ы обновления 4→1), D5 (return title
size≠paint), D6 (displayName 5 из 6), D7 (словарь standby-reason),
D8 (нет desktop CI-линии), D9 (restoreForkToolbarActions без вызова),
D10 (5 lifecycle-тестов зарегистрированы без тела), D11 (annotationActionsSection).
Device-приёмка beta12 не начана: `8419a4c` только запускается на устройстве.

**Хеш beta12 — выполнено и отражено в серии:** FB2-fingerprint переведён с
SHA-256 на CRC-32 (8-hex; `crc32.h` добавлен патчем 040, записи
`KFB2FP01`/`KFB2IDX1`), `layoutFontChecksum` — CRC-32+size (081 absorbed
upstream), 066b-skip inspection hash сохранён (`opening_job.cpp:116`,
`publication_fb2.cpp`). Остаток
[crc32-задачи](doc/reports/beta12-crc32-font-checksum-task.md):
`kobalt-system-sha256:` → `kobalt-system-crc:` (`engine_document.cpp:463`
всё ещё SHA-256) + тесты identity шрифтов.

**Следующее действие:** [рабочий план](#рабочий-план) — очередь из 10
пунктов, дефекты первыми (пункт 1 — D12, отдельный коммит патча с CI;
D12 и D5 требуют device-проверки). Attribution 090 не начат.

Предложение по развитию FB2 и режима комиксов (фазы 0–3: корректность →
производительность → фичи) — [beta12-fb2-comics-roadmap](doc/reports/beta12-fb2-comics-roadmap.md);
по выбору пользователя 2026-12-15 пункты фаз 0–2 **зафиксированы в
[рабочем плане](#рабочий-план)** (решение [D16](doc/fork-decisions.md)),
ограничения roadmap (2.5 «по запросу», фаза 3, не-цели) сохраняются.

**Блокеры:** device-приёмка не начата; локальных cmake/qmake/docker нет, сборка только в CI. Desktop-линия beta12 работает и зелёная с `a08266a3` (D8+D10 закрыты); D4 `76548a90` тоже зелёный по трём линиям.

**Валидация:** offline — scripts 6 OK, patch-series 15 OK + 1552 runtime
identical, en/ru 2123/2123, `git diff --check`. Незапущено: нативная/Qt5
сборка локально, device-проверки D12/D5/D13. Lifecycle/desktop/fork-тесты
бегут в desktop-линии CI (зелёные с `a08266a3`; D4 `76548a90` — три линии success).

## Закрыто в текущем цикле

| Задача | Статус и основство |
|---|---|
| FB2 нижние сноски: индекс, текст, inline и отступ | **done / device accepted**. Пользователь проверил три прежних примера и подтвердил работу. Реализация100079: текст0.64rem, индекс0.512rem, CSS-отступ; EPUB не менялся, новая версия кэша не вводилась. [Разбор и приёмка](doc/archive/beta11/beta11-device-046b3aac-review.md). |
| Автоматический standby при длительной работе / задержка full count | **done / no longer reproduces, user confirmed**. В новом прогоне запрос во время Full document получил engine-busy/false, suspend внутри работы отсутствует. Пользователь подтвердил закрытие. [Доказательства и итог](doc/archive/beta11/beta11-automatic-standby-5e0008e.md). |
| Patch-only, версионный registry, перенос внешних материалов | **done / implementation and scoped CI verified**. Beta11 CI; beta10 CI47335035873 SUCCESS на bce11cc0. Старое ожидание CI снято. |
| B11-LARGE-FB2: большая FB2 с изображениями | **done / device accepted**. Все дефекты закрыты: B1 (066a+072), B2 (069), B4 (067), B5 (070). B3 не воспроизвёлся (071 diagnostics готовы). Cold open 203МБ: 38.6с (−9.1с). [Вердикт 072](doc/reports/beta11-072-verdict.md). |

Принятый цикл сносок/сна/большой FB2 закрыт. Исторические расследования
архивированы в [`doc/archive/beta11/`](doc/archive/beta11/). Не требовать
повторного теста без нового воспроизведения.

## Закрыто: большая FB2 с изображениями

**Статус: закрыто; полный разбор перенесён в
[архив плана](doc/archive/beta11-plan-large-fb2-closed.md)** — слои 055–062,
хроника device-ранов run110–run118, решения D13–D15, политика репозитория.
Исходный журнальный текст — в git-истории этого файла (коммит до `b80819aa`).

| Итог | Статус |
|---|---|
| B1 хэш ~11с | **закрыт**: latency hiding отклонён после тестирования как сложный в отладке, хеш переписан 066b/072 — cold open 47.7→38.6с (−9.1с), smoke малых книг PASS; в beta12 хеш на CRC-32 (чекпоинт beta12). [Вердикт 072](doc/reports/beta11-072-verdict.md) |
| B2 retained-reopen | FIXED (069); в последних прогонах не воспроизводился |
| B3 intraprocess cache miss | диагностика (071) готова; не воспроизводился |
| B4 / B5 | ПРИНЯТ (067) / FIXED preventive (070) |
| Device-приёмка оригинала | **закрыта** (`5448778b`, build `6c5f4af9`): A1–A6 PASS-A, turns/TOC/exact position/cancel/close/smoke малых/separated preload приняты, Hybrid-поиск 063/064/065 подтверждён — [вердикт](doc/archive/beta11/beta11-run118-blocka-verdict.md) |
| Слои 055–062 | закрыты, все scoped CI PASS; решения [D13/D14/D15](doc/fork-decisions.md) |

Границы: separated large-book preload device check остаётся отдельным
(ordinary preload его не заменяет); 057 не считать device fix; старые
unrelated crashes — [отдельно](doc/archive/beta11/beta11-separate-crashes-3460536.md),
не смешивать; принятые сноски/сон не возвращать в pending.

## Незакрытые проверки, не блокирующие принятый цикл

| ID | Статус | Следующее действие / граница |
|---|---|---|
| B11-HYBRID-DEVICE | **scheduled in combined run118 handoff** | В [аудите Hybrid](doc/reviews/beta11-fb2-hybrid-audit.md) остаются отдельные проверки: счётчик до/после adoption, TOC jump, поздний source search, ручные границы основного текста и сохранение позиции. Есть scoped CI и прежнее подтверждение TOC, но сегодняшняя приёмка сносок не означает прохождения всего checklist. Не расширять автоматически до полного corpus. Чеклист расписан в [сводном хендоффе](doc/archive/beta11/beta11-run118-combined-device-handoff.md). |
| B11-UI-DETAILS | **deferred / no blanket device acceptance** | Полная проверка длин RU-строк, EN/RU имён стилей, отдельных About/font экранов не записана как выполненная. Только точечная проверка при необходимости; не возвращать старые уже принятые UI-задачи. |
| U11-FONT-CACHE | **deferred / documentation reconciliation** | Старый [upgrade checklist](doc/reports/patch-series/beta11-upgrade-checklist.md) требует сверки upstream88c417a и fork font identity. Beta11 уже перенесена, дефект кэша закрыт пользователем; сверить итог реализации/документа без автоматического нового исправления030. |

## Отложенные расширения и наблюдения

- **deferred / reassess after B11-LARGE-FB2 diagnosis:** saved-middle, секционная
  FB2-модель и prefix tuning; ленивые binary, bounded image decode/cache и lifetime
  крупных буферов — новые кандидаты, не начатая реализация.
  [Применимость и ограничения](doc/archive/beta11/beta11-large-fb2-roadmap.md).
- **deferred:** расширенная corpus/stress/multi-column матрица — по конкретному
  дефекту или новой структуре, а не все сочетания ради формального покрытия.
- **deferred / needs reproduction:** прежние EPUB-counter и freeze наблюдения.
  Нет нового воспроизводимого сценария; не выдавать за активные подтверждённые
  beta11-дефекты и не объявлять исправленными сегодняшним сообщением.
- Ввод номера страницы книги и R10 — не реализованные возможные расширения,
  не обещанный следующий этап.

## Правила продолжения

Three-turn/quiet gate, ручной сон, безопасное сохранение, EPUB upstream ownership
и пользовательские данные сохраняются. Новая работа — по выбранной оставшейся
проверке или новому дефекту, не по pending из архивного журнала.
При совместимом Bootstrap и неизменном payload основной пакет — малый
reader-library overlay; текущая приёмка не требует обновления/пересборки.

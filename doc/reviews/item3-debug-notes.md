
## Round 10 (17.12.2026, логи 973b5f0: B1–B4 + дефект поворота комиксов)

### Логи
Коммит `973b5f0` (пользователь): `external/reports/archive/beta12/29a3422/diagnosticsB{1..4}.zip`
— блоки плана тестирования B1–B4. Восстановление git после wipe #6
(mixed reset на 8419a4c): `reset --mixed 973b5f0` + `checkout --` зипов.
/tmp снова wiped — экспорт /tmp/kw1 пересобран (upstream fetch + apply.py).

### B1 — телеметрия 1.2b: ГЛАВНАЯ ПРИЧИНА НАЙДЕНА
- Cold open: `model-layout-split slice=true`: **render_ms=1305, columns=0,
  comics=0**; opening-phases prepare 483 / parse 244 / paginate 1583;
  open-end 19395 мс.
- **Full document 15024 мс** (baseline 15040 ✓):
  `model-layout-split slice=false`: **render_ms=14453, columns_ms=0,
  comics_ms=0** → 14.45 с из 15.0 с = `engine_->Render()` (crengine);
  groupColumns/rebuildComicSpreads ≈ 0. Правило плана (<10 % fork-доля)
  выполнено → **fork-код не при чём; дальше crengine Render.**
- `full-build-stage`: stage2→3 на 19:52:52, split на 19:53:06 →
  стадия Pages ≈ 14 с (parse/prepare ≈ 1 с).
- Hot: cache hit, paginate 13 мс, open-end **357 мс**.
- Решение по 1.2b: оптимизация = внутри crengine (отдельный тяжёлый
  контур); фоновый статус и −32 % к β11 (22.1 с) уже достигнуты —
  предложить пользователю принять или заказать in-engine сплит.

### B4 — дефект: поворот книжный→альбомный, одна страница + пропуск
Симптомы подтверждены логами и скринами (screen_005 = стр.10 одна по центру,
screen_007-2 = разворот 10|11, screen_006 = 12|13):
- **Каждый поворот**: `render-end page=0, loaded_pages=1,
  book_fraction=0.056–0.073` — это ОКНО ГЛАВЫ (срез), не книга;
  `page-turn-*` после: `loaded_pages=66, book_fraction=-1` — вся книга.
- Цепочка: `ReaderSession::resize` при hybrid
  (`renderingMode::countsInBackground()`) ставит `desiredChapterMode=1`
  → `RenderLayout` → `setChapterMode(fast)` → срез; срез картинок при
  текстовом бюджете = **1 страница без разворота** (комикс-страницы без
  текста → slice из 1 страницы), позиция садится на page 0;
  первый тап усыновляет целую книгу (full-document-ready) и прыгает на
  spread 5/6 → «поворот пропускает страницу следующей за открытой»
  (партнёр разворота никогда не показывался).
- **Фикс (патч 050, sha `22df2798…`, коммит 7cd743c4)**: в
  `ReaderSession::resize` и `requestAppearance` — при
  `appearance::comicsModeKey` (`comics_reading_mode`) в desired/next НЕ
  форсировать chapter mode (`desiredChapterMode=1` /
  `chapterMode>0 → -1`) → поворот идёт через `applyAppearance` по всей
  книге → `rebuildComicSpreads` в альбомной → разворот на позиции сразу
  (поведение «ранее»).
- Проверки: детектор diff -r = 0; scripts OK; unittest 15 + PASS:1552;
  текстовые тесты ротации (reader_session.cpp:2087 «On rotation Hybrid
  returns to the chapter») не задеты (guard только comics).
- Пробел тестов: нет comic-фикстуры для session-теста — автопокрытия
  ротации комиксов нет; подтверждение = устройство (повтор B4).

### B2/B3 (быстрый проход)
- B2: 8930 событий, есть `font-preview-bitmap` (выбор шрифта) — детальный
  разбор identity/инвалидации (пп. 104/175) — следующим шагом.
- B3: 24549 событий, engine-work есть — сверка с baseline — следующим шагом.

## Round 11 (17.12.2026): B + D по 1.2b — телеметрия crengine и кэш парса

Решение пользователя: выполнить B (сплит внутри crengine) и D (убрать
повторный parse), готов замерить снова.

### B — `crengine-render-split` (патч 040)
Таймеры фаз последнего layout, читаются адаптером сразу после `Render()`:
- `lvtinydom.h`: struct `ldomRenderSplitTimes` {total, doc, style_init,
  layout, finalize, view_post, pages} + `ldomRenderSplit()`;
- `lvtinydom.cpp` (`ldomDocument::render`): style-фаза (dropStyles→
  initNodeRendMethodRecursive), layout (`renderBlockElement`), finalize
  (gc+Finalize+serialize), doc-итог; сброс фаз на входе;
- `lvdocview.cpp` (`LVDocView::Render`): сброс всех полей на входе,
  total/view_post (включая updateSelections/swapToCache ≤100 мс) + pages;
- `reader_source.cpp`: событие `crengine-render-split` сразу после
  `engine_->Render()` рядом с `model-layout-split` (open и full-build —
  один путь, событие покрывает оба).
Ожидание по B1: total ≈ 14453; doc ≈ render_ms; вопрос — доля style_init
(пересборка стилей 212 МБ DOM) vs layout (набор/переносы) vs finalize.

### D — сохранение распарсенной книги (патч 070)
В `prepareFullDocument` на раннем выходе `if (full_) return Ready` — один
idle-шаг `full_->saveDocumentCacheStep(20)` (если `!openedFromCache()`).
Раньше cr3 писался только после адопции (`bookFraction()<0` в
book_opening_pipeline) → сборка до адопции/в другой сессии парсила файл
заново (B1: `model_cache_hit=false`, `model_parse_ms=601`). Теперь:
готовая книга пишет свой parsed-book по 20 мс/idle (машинария
существующая: swapToCache/updateCache), поздние сборки и следующие
сессии бьют в кэш → parse 601 → загрузка кэша. Частичный файл
обрабатуется как miss (dirty-markers), безопасно.
Ограничение для замера: первая сборка книги в сессии (и поворот ДО
готовности сборки) парсит как раньше — выигрыш виден на 2+ сборках/сессиях.

### Проверки
Детектор apply = 0 байт; scripts OK; unittest 15 + PASS:1552.
Спайс: 040 (lvtinydom.h/cpp, lvdocview.cpp; base patches[:3], sha
532bd18e…), 070 (reader_source.cpp; base patches[:6], sha 3d23104e…).

### Замер (следующий прогон пользователя)
1. `crengine-render-split` в логах открытия и полной сборки → таблица
   фаз (style_init / layout / finalize / view_post) — по ней решение об
   in-engine оптимизации (вариант B шаг 2).
2. `model_cache_hit` + `model_parse_ms` у full-build после первой
   готовности (D): ожидается hit=true и parse ≪ 601 при достаточно
   поздней 2+ сборке.
3. Повтор базовых: cold open-end, hot open-end, Full document.

## Round 12 (17.12.2026): разбор B2 (шрифты) и B3 (регрессии) из 29a3422

### B2 — шрифты (8930 событий, 1 сессия, 19:54:38–19:56:34)
Чек-лист beta11-device-test-checklist.md §11–13, «критерии провала»:
- §11 регистрация: ошибок `font registration failed` — 0 ✓;
  `kobalt-system-sha256:` — 0 ✓ (критерий провала не сработал);
  identity `kobalt-system-crc:` в events НЕТ вообще — позитивный
  критерий из events ненаблюдаем (нужен отладочный лог/другое событие).
- §11 список шрифтов: font-picker-open ×2, appearance-preview ×2,
  font-preview-bitmap ×29 все ok (15–59 мс), preview-end failed=false ✓.
- §13 repagination: **НЕ выполнено** — font_list=906077355 одинаков во
  всех 5 layout-checks: пользователь листал превью, но шрифт не
  ПРИМЕНИЛ → смены шрифта и repagination в прогоне не было.
- §12 кэш страниц: все 5 открытий `cache_hit=false`,
  document_cache_hit=false; document-cache-save в конце 1 мс;
  «повторное открытие из нового кэша» — НЕ протестировано (одна сессия,
  один close в конце); холодность первого открытия согласуется с
  инвалидацией старых .cr3 ✓ (но и с удалением кэшей — неотличимо).
- Замечания на выходе: `native-export-end failed:
  error.position_has_no_source_chapter`, native-save mapping_failed
  (time-only), nickel-recent-book rejected; `book-close total 2387 мс`
  (sync 686 + checkpoint 495). fingerprint-gate-detail — severity
  activity (не ошибка) ✓.

### B3 — регрессии (24549 событий, 4 книги, 19:57:56–20:01:50)
- Открытия: малый FB2 **444 мс** (cold) / **158 мс** (hot,
  chapter-count cache_hit=true) — small-book smoke, закрытый пробел β11 ✓;
  большой FB2 2253 мс (индекс уже тёплый после B1/B2);
  EPUB 1034 мс. Повороты 26–71 мс ✓, зависаний нет (max операция =
  engine-open 4832 мс = адопция whole-book в фоне, не close).
- Sleep: 15/15 suspend OK (B2: 6/7 — одна попытка errno1 guarded,
  повтор OK). USB: 0 событий — в прогон не входил. Комиксы: 0 событий —
  коридор 903c221 в B3 не проверялся.
- **Позиция FB2: дефект воспроизводится** — закрытия сессий 1–2 (FB2):
  native-export failed `position_has_no_source_chapter` ×2 (в B2 тоже),
  native-save time-only, recent-book rejected → следующее открытие
  `saved_position=false` (позиция потеряна). EPUB (сессии 3–4):
  native-save **verified** ✓. Классификация: **известный
  Nickel-export quirk из β11** (beta11-fb2-device-57c7925.md:46 —
  «Nothing new»), НЕ регрессия β12, но критерий чек-листа «позиция
  восстанавливается для FB2» формально не закрыт.
- **book-close: 2400/2410/2420/2942 мс** против β11-базы 1543–2107
  (run118, 13 шт) и 1552/1760 (d2e1349) → **+300…800 мс, +25–40 %** —
  наблюдение, нужен like-for-like (та же книга); раскладка сейчас:
  sync 627–719, checkpoint 476–561, native 102–131, controls-prepare
  2.1–2.2 с в каждой операции закрытия.
- 5 warning main-thread-wait = те же 50–100 мс nickel-bridge waits,
  что и в β11 (никакой новой семьи) ✓. severities: 0 error.
- Закладки/заметки/поиск/USB/reboot — в events не представлены
  (не тестировались или не логируются).

### Итог
Новых регрессий β12 в B2/B3 не найдено; всё найденное = известные
quirk-семьи β11 либо непокрытые пункты. Открытые вопросы: (1) критерий
§11 identity не наблюдаем в events; (2) §12/§13 требуют повторного
открытия и применения шрифта — в следующем прогоне; (3) close +25–40 %
к β11 — проверить like-for-like.

## Round 13 (17.12.2026): разбор B2/B3 закрыт, доработка диагностики под B5

- B2/B3 разобраны (round 12). Уточнения пользователя: поиск, сноска+
  возврат, позиция — проверены им и работают; перезагрузка и USB —
  проверены ранее (USB без отладки, позиция не теряется); **смену шрифта
  с пересчётом он наблюдал в B2** — подтверждается событиями: два
  render-end 4188/4497 мс в моменты appearance-preview (19:55:41 и
  19:56:16), т.е. §13 выполнялся, но в логе НЕ было события, называющего
  смену шрифта (font_list в layout-check не менялся) — пробел диагностики.
- Идентификация книг B3 (state.json = последняя книга):
  S1 малый FB2 (7115 зн., 1 гл.) close 2420; S2 = «FB2 со сносками»
  (554991 зн., slice:true, whole-book 681 стр.) close **2942**; S3/S4 =
  `Comics/Sin City vol 5.kepub.epub` (124 стр.) close 2410/2400, hot open
  157 мс (chapter cache hit). B2 = `Толстая Татьяна - Кысь.fb2` close 2387.
  Текстовый EPUB из плана B3 в лог не попал.
- **Доработка диагностики (этот коммит):** (1) `book-close` + `book`
  (reader_coordinator.cpp, 040); (2) `font-applied {from,to}` по
  `font_face` в ReaderSession::requestAppearance (050); (3)
  `font-identity {file,digest,bundled}` в layoutFontDigest (070) —
  закрывает наблюдаемость §11 (kobalt-system-crc) и §13 (смена шрифта).
- План нового прогона: `doc/reviews/beta12-b5-verification-run.md`
  (close like-for-like на «сноски», шрифты, повторное открытие, позиция).
- Проверки: детектор 0 байт; scripts OK; unittest 15 + PASS:1552.
  Спайсы: 040 d2fb4360, 050 04f8afda, 070 1177ed66.

## Round 14 — comics rotation: spread drawn on ready (events-4)

- Жалоба: «проблема с переходим в альбомный режим для комиксов не
  решена» + events-4.json (19124 событий) + 2 скриншота (1264×1680
  портрет и 1680×1264 альбом — обе картинки = ОДНА страница комикса).
  Лог со сборки ≥ `c18a4df3` (`crengine-render-split` есть), но
  `book-close` без поля `book` → сборка между `c18a4df3` и `5fa5dad3`.
- Книга = `Comics/Sin City vol 5.kepub.epub` (124 портр. / 66 альбом.
  стр.), сессии с `auto_rotate` on (20:03 и 22:17). Хронология
  поворота: `reader-resize-end` → `rotation-blank-skipped` (старый
  кадр остаётся) → **slice-рендер** (`render-end loaded_pages=1,
  book_fraction=0.056`, 405 мс) → через ~2 с `full-document-ready
  from_cache:true pages:66` → `publish` + `prepareFullDocumentTurn`,
  **но без перерисовки**: «The turn does the rest» — кадр обновляется
  только первым тапом (`page-turn-painted whole_book:true` на 4–6 с
  позже). Скриншоты = этот стейл-окно (single page в альбоме).
- Сессия 22:19 (`Техногенные`, comics=false): ходы `whole_book:false`
  = штатный chapter-mode гибрида для текста, не баг.
- **Корень (остаток комикс-фикса `7cd743c4`)**: resize-гард comics
  только НЕ ставил `desiredChapterMode=1`, но и не запускал рисунок,
  когда целая книга для нового размера доехала в фоне; адаптер в
  момент рендера ещё держал chapter-slice → single page.
- **Фикс (engine-only):**
  1. `reader_session.cpp` resize(): comics → `desiredChapterMode=-1`
     + `redrawOnFullReady_=true`; `reader_session.h` — флаг.
  2. `book_opening_pipeline.cpp` Ready-ветка: после
     `prepareFullDocumentTurn` — если флаг && кадр ещё slice
     (`frame.state.contains("book_fraction")`) && `!running` →
     `request(false, RenderReason::PageLayout)` → `swapToFull` →
     whole-кадр рисуется сразу (через ~0.1 с после ready, а не на
     первом тапе). `open()` сбрасывает флаг вместе с
     `fullDocumentPending_`.
  3. Гард только comics: текстовые повороты не тронуты — тесты
     «Rotating after adoption must go back to the chapter» задеты
     быть не могут (флаг не ставится).
- Спайсы: 050 ← `reader_session.{cpp,h}` (base `/tmp/kw040`, sha
  → `c687c5b4`), 020 ← `book_opening_pipeline.cpp` (base
  `/tmp/kw010` = серия[:1], sha → `d4c4e312`); series.json:21,45.
- Проверки: детектор `/tmp/kw2fresh` vs kw1 = **0 байт**; scripts 7
  OK; patch-series **15 OK + PASS: 1552**. Локальной сборки C++ нет —
  компиляция/юниты = CI.
- Риск-заметки: `request(false)` в узком окне может отменить
  pending-turn (окно = idle-момент пайплайна, на практике пусто);
  флаг при `running=true` не поглощается и переживает до следующего
  ready — безвреден (гейт на slice-кадр).

### Round 14b — B5-прогон в логе + фикс book-close

- Пользователь залил `external/reports/af54f94/diagnostics.zip`
  (запуск 23:23–23:35, книга `118-1-HYBRID-A5.fb2` = «сноски»
  554991 зн., 681 стр.). Результаты B5-плана:
  - **close ×2: 2361 / 2307 мс** (checkpoint 484/506, sync 631/669,
    native 90/114) — лучше B3 (2942), но выше β11 (1543–2107).
  - **Шрифты:** font-applied ×2 = NV Literata→Avenir Next→NV Literata
    (A→B→A ✓); font-identity ×412 (по событию на файл шрифта за
    раскладку, bundled=true) — наблюдаемость §11/§13 закрыта.
  - **Кэш:** fb2-startup-plan/fb2-cache-layout-check `cache_hit:true`
    на 3-м открытии (23:33), document-cache-save ×3, открытие
    2340 (cold) / 111 (hot) / 2772 (cache) / 111 мс.
  - **Позиция:** `saved_position:true` ✓; native-save ×2 =
    `result:"time-only"`, `mapping_error:
    error.position_has_no_source_chapter` (известный разрыв
    native-export, не потеря при чтении).
  - full-document-ready ×1 (from_cache:false, 681 стр., 1264x1613).
- **book-close в этом логе БЕЗ `book`** — фикс `5fa5dad3` читал
  `run.session->state()` = `frame.state` (координаты кадра), где ключа
  «book» нет вовсе → поле никогда не попадало. Исправлено в kw1:
  `run.identity` (тот же источник, что у reader-shown/preload).
  Спайс: 040 ← reader_coordinator.cpp (base `/tmp/kw030`, sha →
  `f91bd75c`), series.json:37. Проверки: детектор 0; scripts 7 OK;
  patch-series 15 OK + PASS 1552.

## Round 15 (18.12.2026): comics-landscape v2 — пауза и одиночная страница (events-5)

### Диагностика (фидбек пользователя: spread есть, но «с паузой», после
### поворота показывается одна портретная)

- events-5 (24983 событий): поворот = двухфазный resize; фаза A
  (`reader-resize-text` → `session->resize`, 5.5–14.7 мс) → render
  ~700 мс (`render-end`: move 73, capture 622, **image_ms 606** =
  `paintComicPage`/crengine-рендер спреда) → фаза B (0.003 мс) →
  `reader-resize-end` → flush ≈ 0.8–1.2 с. Всё это время E-ink держит
  старый портретный кадр.
- Причина «показа одной»: `page_animation.cpp` (upstream-код, в патчах
  010–070 отсутствовал) гасил пустой firmware-апдейт ротации
  (`rotation-blank-skipped`) — экран очищался только когда Qt сам
  дописывал новый кадр.
- Кэш: на rotation-render decoded-статистика НЕ двигается
  (misses 3→3, hits 0, bytes 11.7 МБ) — рисование шло мимо
  exact-кэша `decodedImage(name,size)` (пиксели другой ориентации
  имеют другой размер). Повторные повороты каждый раз декодировали
  PNG заново (606/286 мс).
- `keptPixelsPaused` откачан: включается только при dark-mode
  (`skipKeptPixels` в page_draw_buffer.h), в прогоне light — не он.

### Фикс v2 (три части)

1. **Blank вместо stale** — `submitPageAnimation` больше не пропускает
   пустой firmware-апдейт: диагностика `rotation-blank-submitted`,
   кадр старой ориентации не показывается ни секунды.
2. **Кадры по размеру** — `EngineDocument::framesForSize_`: смена
   размера без смены оформления (`!styled && !regroup`, те же
   columns/spacing) переносит `cache_`+`placeholderPages_` в
   `framesForSize_[old]` и возвращает кадры нового размера из
   прошлого визита → повторный поворот отдаёт готовый кадр без
   перерисовки (trim держит ≤3 кадра на размер). Любое изменение
   оформления/контента/размеров-кэша чистит и `framesForSize_`.
3. **Переиспользование пикселей** — `ResourceCache::decodedImageAnySize`
   + `scaleDecoded` (`CRe::qSmoothScaleImage`) в
   `DeferredImage::Decode`: после exact-miss берём пиксели той же
   картинки с любого размера и масштабируем под raster-target
   (в ~5–10× дешевле полного decode) + событие `decoded-reuse`
   (from_w/h → to_w/h). Кладётся через `keepDecodedImage` под
   целевой размер (следующий точный hit).

### Спайсы

- 020 ← `tests/pewter/refresh_qt5.cpp` (новый контракт: blank
  проходит, 5→6→7; sha → `d4d47b97`).
- 040 ← `engine_document.h` (RetainedFrames/framesForSize_),
  `resource_cache.{cpp,h}` (decodedImageAnySize); sha → `9ae3dbd3`.
- 050 ← **новая секция** `hosts/kobo/display/page_animation.cpp`
  (upstream-файл, секции раньше не было); sha → `96fd2b51`.
- 070 ← `engine_document.cpp` (свап кадров + framesForSize_.clear()
  во всех местах cache_.clear()), `reader_source.cpp` (scaleDecoded +
  reuse в Decode); sha → `004a758c`.

### Проверки

- apply.py → `/tmp/kw4` == `/tmp/kw1` (0 байт) — серия воспроизводит
  дерево изменений; все sha256 в series.json сверены.
- Brace/paren-баланс всех правленных файлов: дельта к базе 0.
- Тесты на rotation-blank-skipped в других файлах нет; юниты = CI.

### Что смотреть в следующем логе пользователя

- `rotation-blank-submitted` (пустой апдейт проходит) и ОТСУТСТВИЕ
  кадра одиночной портретной страницы после поворота.
- `decoded-reuse` на первом повороте (если путь cacheable активен —
  иначе это следующий шаг: GetRasterTargetSize/smoothscale).
- `cached_pages` сразу после второго поворота в ту же сторону = кадр
  из `framesForSize_` (2–3, мгновенный субмит).

### CI-раунд 1 (50274796552/576): 2 ошибки компиляции, фикс

- `engine_document.cpp:1543/1544` — **redeclaration** `previousSize` /
  `previousColumns`: в `updateAppearance` они уже объявлены на :1456-1457
  (до обновления членов — ровно нужная семантика) → мои дубликаты
  удалены, условие использует существующие `previousSize`,
  `previousColumns`, `previousSpacing`.
- `qhash.h:110` — **нет `qHash(const QSize&)`** в Qt5-сисрутке →
  `QHash<QSize, RetainedFrames>` → `QMap<QSize, RetainedFrames>`
  (QSize имеет `operator<`; take/insert идентичны).
- Доп. страховки в том же правке: `!slices()` в условии свапа
  (перенумерация слайсов ломает ключи кадров) и **возврат кадров**
  в rollback-ветке `swapOnly_` (иначе size_ откатывается, а cache_
  остаётся от другого размера).
- Спайсы пересобраны: 040/070 откат к `9277dfa8` + повторный
  append (дубликатов нет, `QHash<QSize` в патчах нет),
  sha → `af8640c8` / `2bc4eef0`; apply.py → `/tmp/kw5` == kw1.

### CI-раунд 2 (50276890020/069): нет и qHash(QSize), и operator<

- Qt5-сисрутка не даёт ни `qHash(const QSize&)`, ни `operator<(QSize)`
  → контейнер по ключу-размеру не работает вовсе. Вместо
  `QMap<QSize, RetainedFrames>` — **одиночный слот**:
  `QSize retainedSize_` + `RetainedFrames retained_` (по условию
  задачи хранится ровно один «другой» размер). Свап: вынуть чужие
  кадры (если `retainedSize_ == size_`), положить свои; очистки =
  `retainedSize_ = {}; retained_ = {};` (6 мест).
- Спайсы 040/070 снова откат к `9277dfa8` + append (sanity: нет
  QHash/QMap-по-QSize и framesForSize_ в патчах), sha →
  `d9b46f25` / `f801030b`; apply.py → `/tmp/kw6` == kw1.

### CI-раунд 3 — 3/3 green (`1ebc3484`)

- Beta12 build (qt5 device package) ✓ 5m44s; Beta12 desktop fork
  tests ✓ 5m17s (компиляция + 1552 юнита); migration audit gate ✓.
- Готово к устройству: смотреть `rotation-blank-submitted`,
  `decoded-reuse`, мгновенный кадр на повторном повороте.

## Раунд 16 — «проблема не исправлена»: одна вертикальная страница при холодном повороте (v3)

### Отчёт пользователя (`b84bbcb`, логи проверки `1ebc348`)

Сценарий: холодное открытие → режим комиксов → смена формата экрана на
альбомный. «Отрисовалась одна вертикальная страница, затем экран
обновился и отобразились две.» v2-критерий (сразу spread, без паузы)
формально засчитан не был: одиночный кадр показан.

### Таймлайн rotation #3 из `/tmp/diag1ebc/diagnostics/events.json`

- 10:56:30.495 — resize-text vp=1680x1264 + `request(true, PageLayout)` = render id=5;
- 30.882 — frame-ready id=5 (**385 мс**) = chapter-slice, ОДНА страница;
- 31.115–31.131 — resize refresh (`resizePending` гаснет в publishResize) —
  и **флушки кадра id=5 нет**, но `showPageImage` уже принял его;
- 31.175 rotation-blank → 31.752 full-doc-reset → 32.303 full-document-ready
  1680x1264, 66 стр, `from_cache=TRUE`;
- 32.386–32.419 refresh (флаг снимется 32.397) → 32.400–33.036 render id=6
  (637 мс, spread 2 img) → 33.315 flush — «показались две».

**Корневая причина:** ветка завершения транзишна в `Reader::refresh()`
(`resizePending && !resizeTimer && !busy…`) истинна в 31.115 →
`setViewportTransition(false)` → `showPageImage` публикует кадр id=5
(одиночная страница), а spread приходит только через 1.2 с. В
prepared-пути поворота `setViewportTransition(true)` на resizeEvent не
ставится — окно для публикации slice-кадра открыто.

### Фикс v3 (070, новые секции; сплайсы 030/050 не тронуты)

- `reader_session.h` — геттер `wholeBookRedrawPending()`:
  `redrawOnFullReady_ && !whole_book_failed && !whole_book_memory_limited`.
  Фолбэк: упавшая/лимитная сборка не приходит → гейт отпускается →
  показывается slice-кадр, как до фикса (fail-open).
- `reader_refresh.cpp` — блок завершения транзишна:
  `if (session->wholeBookRedrawPending()) setViewportTransition(true);
  else if (!resizeTimer && !busy && preview-ok) setViewportTransition(false);`
  (`resizePending &&` убран — publishResize гасит его раньше, чем Ready
  снимает флаг, иначе транзишн залип навсегда). Пока гейт поднят:
  placeholder (серые линии, тач глохнет), `showPageImage` не берёт id=5.
- `reader_session.cpp` — событие `whole-book-redraw-wait` (width/height)
  в comics-ветке resize — маркер окна ожидания в следующем логе.
- Окно закрывается синхронно: Ready-ветка (`book_opening_pipeline`)
  снимает флаг и зовёт `request` → `dispatch` ставит `running=true` в том
  же стеке — промежутка «флаг снят, busy ещё нет» не существует;
  `prepareFullDocument` пере-сообщает Ready на каждом проходе, поэтому
  пропущенный из-за running обмен догоняется.

### Проверки

- apply.py (свежий полный стек) → `/tmp/kwv3` == `/tmp/kw1`
  (src/tests/assets идентичны) — серия воспроизводит дерево правок;
  sha 070 → `5da28700`, в series.json.
- Пер-патчая уникальность секций: reader_session.{h,cpp} = 050+070,
  reader_refresh = 030+070 — по одной секции на файл в каждом патче.
- Юнитов на транзишн/гейт нет (grep пуст) — регрессия = интеграционные
  viewport/reading_page в CI.

### Что смотреть в следующем логе пользователя

- `whole-book-redraw-wait` в момент поворота;
- ОТСУТСТВИЕ flush кадра одиночной страницы между resize и
  `frame-ready` spread (id=6) — на время ожидания placeholder;
- `full-document-ready ... from_cache` + `frame-ready` спреда —
  интервал = длительность placeholder (≈1–2 с с кэшем; десятки секунд
  на чистой книге — приемлемо: пусто, но не ложный кадр).

## Раунд 17 — v3 подтвердился, но гейт залипал: критическая ошибка на возврате (v4)

### Отчёт пользователя (`e19227b`, логи сборки `22e866e`)

Сценарий тот же. «После поворота экрана увидел страницу-заглушку, затем
отобразились 2 вертикальные страницы, одна страница не отображалась» —
**v3-критерий выполнен** (одиночного кадра нет). «Зато появилась
критическая ошибка после возврата в портретный режим — устройство
залипло на картинке-заглушке, не вызывалось даже меню чтения.»

### Разбор `/tmp/diag22e` (events.jsonl + .previous)

Четыре цикла `whole-book-redraw-wait` (повороты 23:25:42 L, 23:26:03 P,
23:26:41 L, 23:26:53 P) + финальный (23:27:23 L):

- **Цикл 1 (L) прошёл штатно**: id=5 slice (bf=0.008) →
  `Page estimates` + `Full document` → reset → ready(from_cache) →
  id=6 spread → flush. Заглушка → 2 страницы ✓ (описание пользователя).
- **Циклы 2–4 и финальный — НЕ стартовал пересбор**: после
  `neighbours-end` — тишина (нет `Page estimates`/`Full document`,
  нет ready, нет spread-render). Гейт не снимался → placeholder +
  **глушение тача (`ReadingPage::event` при `changingViewport`) →
  меню/тапы мертвы** = «залипло». Финальный цикл: авто-суспенд 27.8–29.1,
  будь-что не поднялось → пользователь power-cycle (boot 23:30:22).

### Корневая причина (код)

`BookOpeningPipeline::refinePageEstimate` — **первая ветка**
`if (engine->bookFraction() < 0)` («whole book is shown» → только
sh-шаги записи кэша → return): после resize-рендера, когда движок
**нашёл и adopt'нул кэшированную whole-book для нового размера**
(id=10/13/14/15: `bf=-1`, `loaded_pages` = число страниц соответствующей
книги), ветка возвращает ДО `prepareFullDocument` → Ready-ветка
(снятие `redrawOnFullReady_`) недостижима → флаг вечен → гейт вечен.
В цикле 1 тот же код работал, потому что resize-рендер дал SLICE
(кэш landscape-книги ещё не существовал → `bf≥0` → ветка не взята →
build → Ready → снятие ✓).

### Фикс v4 (070, новая секция `book_opening_pipeline.cpp`)

В самой первой ветке, до cache-save:

```cpp
if (guard && !guard->running
    && guard->frame.image.size() == guard->desiredSize
    && std::exchange(guard->redrawOnFullReady_, false)) {
    diagnostic("whole-book-redraw-adopted", {width, height}, false);
    guard->request(false, RenderReason::PageLayout);
}
```

- `bf<0` (движок показывает whole book) + **размер кадра == desiredSize**
  (кадр свежий, от нового resize; старокадровый кадр старого размера
  не проходит → гейт держится до нового рендера) → снятие флага +
  `request(false)` → busy синхронно → refresh держит транзишн до
  frame-ready → публикация spread.
- Без флага (обычное чтение) — `exchange` возвращает false, no-op ✓.
- Слайс-кадр (`bf≥0`) — ветка не берётся → существующий путь
  build→Ready (цикл 1) ✓. Падение/лимит — fail-open геттера v3 ✓.
- Покрытие исчерпывающее: после resize-рендера кадр всегда нового
  размера; либо slice (build→Ready), либо whole+размер==desired (v4).

### Проверки

- apply.py свежий полный стек → `/tmp/kwv4` == `/tmp/kw1`
  (src/tests идентичны); sha 070 → `c8dbcdb5` (22 файла).
- Секция в 070 добавлена концом (030/050/020 не тронуты).

### Что смотреть в следующем логе

- `whole-book-redraw-adopted` сразу после `neighbours-end` в каждом
  цикле с кэшем (циклы 2–4 и финальный) — и spread-flush без
  многosekундной заглушки;
- `whole-book-redraw-wait` → (slice-путь) `full-document-ready` →
  spread — для холодной книги (цикл 1);
- отсутствие зависших гейтов: после wake тапы/меню работают.

## Раунд 18 — проверка логов v4: PASS (8/8 поворотов)

### Источник

Логи пользователя к сообщению (`events-6.json`, сборка после `9538ca0c`),
14:30:25–14:38:36: холодное открытие → комиксы → 8 поворотов
(14:37:47–14:38:19) → чистый выход (`exit-save-ready`, `reader-hidden`).

### Результаты

- **8/8 циклов**: `whole-book-redraw-wait` → `whole-book-redraw-adopted`
  → spread-render → flush. Гейт не залипал ни разу (v4 работает).
- **Одиночный/slice-кадр не публиковался**: flush между wait и adopted
  — только rotation-blank; первый контентный flush каждого цикла =
  spread после adopted-рендера.
- **Скорость wait → spread-flush**: 1.24 / 1.27 / 0.47 / 0.47 / 0.97 /
  0.87 / 0.48 / 0.47 с (≤1.3 с; первые два цикла — медленный phase-A
  рендер 759/413 мс из-за первого декода).
- **Тапы живы**: 9/9 `page-turn-input accepted`, 9/9
  `page-turn-painted whole=True`; паузы в таймлайне = паузы пользователя
  (2.3/2.6/3.0 с), не зависания.
- **Холодный путь тоже закрыт**: `full-document-ready` ×2
  (1264x1613, cache=False) до поворотов — build открытия работает;
  ошибок/fail-событий нет.
- **Скриншоты**: портрет — одиночная страница (корректно для портрета),
  альбом — спред 12|13 ✓.

### Статус

Комиксы-альбом v1–v4 закрыты: одиночного кадра нет, заглушка ≤1.3 с,
зависаний нет, меню/тапы работают. Дальше по плану: D12 gate → comics 2.2/2.3.

---

## Раунд 19: диагностика b05a179 на устройстве (логи 33739a0)

Замеры пользователя на big-book (open-start → open-end):

| Проверка | Было (стек без п.1) | Стало (b05a179) | Из чего |
|---|---|---|---|
| холод | 21 421 мс | **26 705 мс** | structure 8 877 + verify-блок 13 073 + model 4 648 + стадии |
| после удаления кэша | ~21–23 с | **39 721 мс** | structure 8 712 + блок 13 015 + синхронный полный layout 14 904 (saved_position → slice=false) |
| горячий | 348 мс | **348 мс** | index_cache 103, verification_skipped, fingerprint v1 reused ✓ |

**Первопричина 1 — блок opening-job на verify (13.07 с = verify_ms ровно).**
`persistIndexCache()` из opening_job (provisional-ветка, digest уже сохранён в
fingerprint-cache) вызывал `waitForVerify()` синхронно → открытие ждало полный
декод-пасс. Fix (`5bca2da`): hand-off — `persistIndexCache` под мьютексом
(`verifyMutex_`/`verifyDone_`) кладёт путь в `verifyPersistPath_` и возвращается
сразу; финальная секция `verifyMain` сохраняет по первому из путей
(cacheFile или hand-off) и только потом взводит `verifyDone_` (прямое сохранение
для завершённой верификации). Взаимоисключение: provisional ⇒ producedFingerprint_
пуст ⇒ top-checks ранний return.

**Первопричина 2 — structure-фаза 8.88 с на 203 МБ.**
Посимвольный цикл `space(c) || Decoder::value(c)` (квадратичная проверка
`space` на `c=='='` после fail) ≈ 8.73 с из них неатрибутировано; tokenize 67,
crc 35, io 4, decode 0. Fix: один инлайн-классификатор `base64Class` по сырым
указателям (`constData()` + постфиксный инкремент), таймер в локальном
`QElapsedTimer` (в лямбде нельзя ссылаться на `subPhase` — ошибка компиляции
CI `f0e006a`, исправлено в `5bca2da`), поле события `index_scan_content_ms`
(legacy `index_scan_sha_ms` = CRC-аккумулятор pass-B).

**Математика регрессии:** −7.8 (structure, сплит) +13.1 (блок verify) = +5.3.
Ожидание после фиксов (CI 3/3 на `5bca2da`): cold ≈ 6–7 с, «после удаления кэша»
≈ 25–26 с (синхронный полный layout 14.9 остался — saved_position/slice=false),
warm 348 мс без изменений. verify_ms ~13.07 vs decode 10.365 старого —
перепроверить по новым логам (index_scan_content_ms покажет остаток скана).

Статус: фиксы закоммичены (`b05a179` → правки в `f0e006a`/`5bca2da`, серия 070
sha `4bc50b10…`), ждём установки пакета с CI 50520668964/965 и повторных
3 проверок пользователя.

---

## Раунд 20: падение 6ae3294 (крушение verify-потока) — символизация и фиксы

**Источник:** `external/reports/5bca2da/crash-reporting.zip` (коммит `6ae3294`):
SIGSEGV в QThread, fault addr `0x13c8`, pc `kobalt.so+0x4fc76c`, build `5bca2da`,
время 18:43:42 — на 11-й секунде фоновой verify-сессии книги
`Cat_Cat - Техногенные катастрофы I15.fb2` (холодный open, slice=50 стр.).

**Символизация** — новый CI-шаг в `beta12-build.yml` (`d23f160`): при наличии
`external/reports/*/crash-addresses.txt` коммит прогоняет addr2line по
build-tree `kobalt.so` той же сборки (таблица адресов — из crash-report:
pc/lr/stек-кандидаты). Результат (run 50529932920):

| адрес | символ |
|---|---|
| pc `0x4fc76c` | `std::atomic<SourceLease::End>::load` ← `lease_->revoked()` |
| lr `0x60740f` | `BinaryIndex::verifyAll` :672 (вызов `stopped()` в chunk-цикле) |
| стек | `verifyMain()::{lambda#1}` — наша лямбда `stopped` |

**Диагноз:** verify-поток прочитал из слота `BinaryDocument::lease_` мусор
`{T*=0x13c0, …}` (T* — не ноль → `!lease_` не срабатывает → обращение к
`end_` по адресу `0x13c8` → SEGV). Слот был испорчен ПОСЛЕ старта verify
(в `open()` до `beginVerify` он валиден — sync-путь им пользовался сотни раз).
Точного «писателя» статическим анализом не поймано: путь verify защищён
(QByteArray/QVector, entries под мьютексом, Decoder/LUT, loadCache с
проверками длин, diagnostics со snprintf-гардами); под подозрение попадает
внешняя порча кучи, которую впервые столкнула с reading'ом ИМЕННО фоновая
verify п.1 (до п.1 verify шёл синхронно в open — параллелизма не было).

**Фиксы (`09b910b` + `4a69e10`, 070 sha `197e0a9b…`):**
1. **verify-поток владеет своей копией lease/cancelled** — `beginVerify`
   копирует `lease_` и `verifyCancelled_` в тело потока; `stopped()` больше
   не читает члены объекта (кроме canary) — конкретная точка краша
   недостижима для порчи слота.
2. **Canary** `verifyCanary_ = 0x4B314F42` ставится в `beginVerify` и
   проверяется ПЕРВЫМ в `stopped()` на каждой chunk-границе: порча объекта →
   событие `fb2-binary-document-integrity` + мягкое завершение verify вместо
   SEGV (диагностика для следующего прогона).
3. **`setpriority(PRIO_PROCESS, gettid, 10)`** для verify-потока (Linux) —
   в логе verify шёл 25.3 с параллельно с чтением и воровал CPU у рендера.
4. **Классификатор structure-фазы → LUT `contentKind[256]`** (вместо
   ветвящегося `base64Class`): content_ms 3.2–4.2 с → ожидается ~0.7–1 с
   (212 МБ; таблица проверена скриптом: 256/256 значений).

**Усиление тестов (пользователь: «усиль тесты»)** — 3 блока в
`tests/unit/publication/fb2_binary_index.cpp`:
- **churn**: 8-МБ binary, verify крутится, пока 200 итераций делают read()
  (параллельный readVerified), heap-churn и 10× открытие/ревок/destroy
  второго документа; после `waitForVerify`: `valid()`, `canCheckpoint()`,
  полное сравнение байтов — воспроизводит обстановку краша.
- **handoff**: provisional-open (пустой fingerprint) → `persistIndexCache`
  во время живого verify → файл обязан появиться после `waitForVerify` и
  переоткрыться как warm (регрессия фикса-блока).
- **close**: revoke → dtor (join) → холодный переоткрытие в чистый cache.

**Статус:** CI 3/3 на `4a69e10` (audit, desktop tests — новые тесты зелёные,
qt5 device). Пакет для устройства — run `50554524511`. Ожидание: если порча
кучи повторится — вместо SEGV придёт событие `fb2-binary-document-integrity`;
content_ms в `fb2-binary-index` покажет эффект LUT.

## Раунд 21 — краш `4a69e10`: dangling `&job` в cancelled-пробе (2026-12-20)

**Отчёт:** `external/reports/4a69e10/crash-reporting.zip`, build `4a69e10`,
19:53:09 UTC (23:53:09 MSK), книга I17, после третьего перелистывания,
~16 мс после `engine-work-start "Neighbour pages and chapters"`.

**Факты:**
- SIGSEGV, fault `0x13c8`, r3=`0x13c0`, r4=0 — та же механика, что у
  `6ae3294`: `atomic<SourceLease::End>::load` по `lease+8`.
- Символизация CI (ран 50557127433): pc = `atomic<End>::load`,
  lr = `BinaryIndex::verifyAll` :674, в стеке — `verifyMain(shared_ptr)::…`
  (lease-фикс в билде ✓), **`bindResources … {lambda#1}` opening_job.cpp:122**,
  `~__shared_count` (destuction shared_ptr).
- **Корень:** `opening_job.cpp:122` передаёт в
  `binaryDocument([&job] { return job.cancelled(); })` — захват **по ссылке**.
  `open()` копирует пробу в `verifyCancelled_`, verify-поток вызывает её на
  chunk-границах **после возврата opening-фрейма** → dangling `OpeningJob` →
  чтение мёртвого `lease_` → мусорный `SourceLease* = 0x13c0` → SEGV.
  `13c0` = 5056 — детерминированное переполнение переиспользованного блока
  (одно и то же значение в книгах I15/I17 — не book-data).
- **Почему НЕ было canary/verify-end:** процесс жив, verify-end для этой
  сессии не дописан — краш внутри stopped()-цепи, не в порче кучи;
  canary-гипотеза не подтвердилась (события `fb2-binary-document-integrity`
  нет).
- **Почему раньше не падало:** до p.1 verify был синхронным внутри open —
  фрейм opening жил всю проверку. p.1 вынес verify в поток, который
  переживает opening — первый вызов пробы на chunk-границе после смерти
  фрейма = краш. Тайминг (8–13 с) = момент, когда verify дошёл до границы
  после завершения opening.

**Фикс `15e1ccf` (патч 070, sha `d3ef6aba…`):**
- `opening_job.cpp:122` → `[lease = job.lease] { return !lease || lease->revoked(); }`
  — семантика `job.cancelled()` идентична, захват по значению (shared_ptr
  копия), ничего не виснет на стеке; shared_ptr придерживает SourceLease
  для verify.
- Синхронные `[&job]`-пробы (`:332` prepareDocumentCache, `:461`
  FolderDictionaries) — безопасны, фрейм жив во время вызова.
- Тест T4 (check.h-блок): value-captured проба с `shared_ptr<bool>` —
  после выхода origin-скоупа `readVerified` детерминированно возвращает
  `Error::cancelled`.

**Проверки:** полный стек `apply.py` → `/tmp/kw_export` **эквивалентен**
протестированному `/tmp/kw` (diff -rq = 0). Ожидание CI на `15e1ccf`.

**Регресс по LUT:** `index_scan_content_ms` 3335/4537 (было 3292/4189) —
ожидание «~0.7–1 с» не подтвердилось;瓶颈 ~15 нс/байт (DRAM/стриминг),
не ветвление. Micro-opt без профилирования на устройстве не продолжаем.

## Раунд 22 — прогон 15e1ccf: фикс dangling-пробы подтверждён (2026-12-20)

**Логи:** `external/reports/archive/beta12/15e1ccf/diagnostics.zip` (коммит `e3633bd`),
книга I18 (212 МиБ raw), 4 сессии, краш-отчётов нет.

- Verify: build 9466 мс (content 3323) → **verify 39 201 мс, `verify_error: 0`,
  `saved: true`** — на прошлых сборках процесс умирал на 8–13-й секунде.
- Тёплое переоткрытие: `index_cache_ms 80`, `metadata_reused: true`,
  `verification_skipped: true` — сохранённый индекс отрабатывает.
- Закрытие книги во время второго verify: `cancelled: true`,
  `verify_error: 3`, `saved: false` — чистая отмена, процесс жив.
- `fb2-binary-document-integrity` не было (2 совпадения grep = unrelated
  `profile-integrity-check`) — canary молчит, порчи кучи нет.
- content 3323–3350 мс — LUT по-прежнему без эффекта (Раунд 21).
- Побочно: `native-export-end failed: error.position_has_no_source_chapter`
  → save `result: time-only` (позиция FB2 — закрытая проверка, без задачи).

**Вывод:** фикс `15e1ccf` принят на устройстве по факту: verify доходит до
конца и сохраняет индекс, отмена и warm-путь работают, крашей нет.

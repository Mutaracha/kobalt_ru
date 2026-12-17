
## Round 10 (17.12.2026, логи 973b5f0: B1–B4 + дефект поворота комиксов)

### Логи
Коммит `973b5f0` (пользователь): `external/reports/29a3422/diagnosticsB{1..4}.zip`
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

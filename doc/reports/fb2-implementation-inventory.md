# FB2 в форке: инвентарь текущей реализации

**Дата:** 28.12.2026
**Зачем этот документ.** Наработки FB2 (200+ файловых записей в четырёх слоях
серии beta 12: `020`, `040`, `050`, `070`) не переносятся на RC1 как есть: RC1
перестроил ридер, а FB2 переходит на контейнерную модель
([`fb2-chapter-cache.md`](fb2-chapter-cache.md)). Документ фиксирует, **что
именно сделано**, где это лежит и что из этого нужно перенести в новую
архитектуру, чтобы ничего не потерять.

Источник кода: beta 12 (`288a2bdb…`) + серия `platforms/beta12/patches`
(дерево — `python3 scripts/prepare_source.py --version beta12`).
Цифры строк — по экспортированному дереву на 28.12.

---

## 1. Границы FB2-части

| Слой | Файловых записей | Что делает |
|---|---|---|
| `020-fb2-engine-core` | 68 | распознавание FB2, публикация, ресурсы, движковые хуки, срезы, комиксы в движке |
| `040-fb2-binary-access` | 31 | бинарный индекс, доступ к `<binary>`, CRC-32, движковые точки входа |
| `050-fb2-gate-telemetry` | 31 | диагностика шлюза, телеметрия, строки |
| `070-fb2-optimizations` | 60 | срезы/окна, оценка страниц, кеш, измеримые оптимизации |

Внутри: 10 файлов `src/engine/blaze/crengine/**` (хуки `koblaze*`),
~44 записи в `src/publication/**`, ~40 в `src/engine/blaze/{adapter,extensions}`,
остальное — UI-панели, тесты, строки, CMake.

## 2. Инвентарь новых файлов (владение форка)

| Файл | Строк | Роль |
|---|---:|---|
| `src/publication/fb2_binary_index.{h,cpp}` | 143 / 822 | разбор FB2 как контейнера: `<binary>` → диапазоны байт источника, CRC-32, структура-first сборка, кеш метаданных |
| `src/publication/fb2_binary_document.{h,cpp}` | 212 / 572 | документ поверх индекса: слоты (fingerprint, parsed-index), `readVerified/size`, инвалидация, бюджеты |
| `src/publication/fb2_resources.{h,cpp}` | 13 / 55 | передача файловых ресурсов в `ResourceCache` с проверкой размера и отменой |
| `src/publication/crc32.h` | 28 | CRC-32 (для fingerprint и проверок записей) |
| `src/publication/publication_fb2.cpp` | 211 | `Publication::inspect` для FB2: имена, размеры, формат |
| `src/publication/fb2.h` | 60 | общие типы FB2 (слоты, fingerprint, `matchesHead`) |
| `src/engine/blaze/adapter/reader_fb2.cpp` | 939 | FB2-ветка движка: открытие, превью, примечания, оценки |
| `src/engine/blaze/adapter/reader_fb2_binary.{h,cpp}` | 7 / 73 | `LVContainer`/`LVStream` над `BinaryDocument` — движок читает `<binary>` по имени |
| `src/engine/blaze/adapter/reader_slices.cpp` | 2220 | срезы одного spine-элемента: окна, переходы, страницы, границы |
| `src/engine/blaze/adapter/font_checksum.h` | 41 | CRC-32 ключ раскладки для шрифтов |
| `src/engine/blaze/extensions/chapter_layout.cpp` | 459 | разметка главы: границы блоков, `koblazeEnterBlock`, входы/выходы |
| `src/engine/blaze/data/fb2.css` | 174 | стили FB2 (используются при парсинге FB2 как отдельного формата) |

## 3. Поток открытия (по шагам)

1. `Publication::inspect` (`publication_fb2.cpp`) распознаёт FB2 по голове
   файла (`fb2::matchesHead`), считает fingerprint (CRC-32), собирает имена и
   размеры ресурсов.
2. `ResourceCache` + `BinaryDocument` (`fb2_binary_document.cpp`):
   - **структура-first**: сканируется XML-скелет и алфавит base64, диапазоны
     `<binary>` записываются без декодирования (первый кадр не ждёт книгу);
   - контрольные суммы записей отложены до `verifyAll()`/первого
     `readVerified()`;
   - кеш: слот fingerprint (по хешу пути) и слот parsed-index (по первым 64
     битам fingerprint), `saveCache()` отказывается писать непроверенное,
     `matchesSource()` — полная проверка байт перед авторизацией поколения.
3. `EngineDocument::openResources` (FB2): `source->fb2Binary`, контейнер
   `fb2BinaryContainer(...)`.
4. `engine_->LoadDocument(stream, …, fb2BinaryContainer)`: единственный
   spine-элемент `Publication::singleFb2ResourceName`; проверка
   `getDocFormat() == doc_format_fb2`.
5. Движок парсит **всю книгу** (для «Нормы 12» — 1,96 млн символов, 22,2 с).
6. Срезы: `setChapterSlices(pages)` + `fb2StartupSlice_`; окно задаётся
   `sliceFirst_/sliceEnd_`, страницы окна — `visiblePages_`, граница — по
   `lastTextPageBefore` (v14). Переходы: `previousSlicePage/nextSlicePage`,
   `turnInWindow`.
7. Рендер, колонтитул (`chromeValues`), телеметрия; фоновая модель оценки
   страниц (`Fb2ModelEstimate`, `advanceMarkupEstimateStep`).

## 4. Движковые хуки (`koblaze*`)

Частота вызовов в дереве (по имени): `koblazeSliceFirst` 22, `koblazeTextLength`
14, `koblazeRelayout` 12, `koblazeFreeDocumentSlots` 12, `koblazeSliceLast` 11,
`koblazeSetSpineWindow` 11, `koblazeRelativeFontSizes` 11, `koblazeChangedMethods`
11, `koblazeSaveLayout` 10, `koblazeCheckCancel` 10, `koblazeDropBlankPages` 9,
`koblazeRestoreLayout` 8, `koblazeFirstBlock` 8, `koblazeSpineItemChars` 7,
`koblazeEnterBlock` 7, `koblazeUnreadFonts` 6.

Смысл групп: срезы (`SliceFirst/SliceLast/TextLength/SpineItemChars`),
раскладка и её кеш (`Relayout/SaveLayout/RestoreLayout/ChangedMethods`),
границы блоков (`EnterBlock/FirstBlock`), ресурсы и шрифты
(`UnreadFonts/RelativeFontSizes/FreeDocumentSlots`), отмена
(`CheckCancel`), пустые страницы (`DropBlankPages`).

## 5. Телеметрия FB2

`fb2-index`, `fb2-fingerprint`, `fb2-document`, `fb2-binary`, `fb2-binary-index`,
`fb2-binary-index-verify`, `fb2-binary-document-integrity`, `fb2-cache-layout-check`,
`fb2-startup-plan`, `fb2-startup-layout`, `fb2-startup-promote`,
`fb2-startup-slice-forward`, `fb2-startup-slice-back`, плюс общие
`crengine-render-split` (`doc_ms`), `render-end`, `header-state`, `open-end`.

Полезные поля (по разборам прогонов): `slice_first_char`, `slice_first`,
`slice_end`, `pages`, `visible_pages`, `page`, `book_fraction`,
`percent_tenths`, `doc_ms`, `elapsed_ms`, `reason` (`position-outside-prefix`,
…), `opening_interrupted`.

## 6. Позиции, страницы, проценты, примечания

- Позиция книги — символьное смещение; `bookFraction()` отвечает началом окна
  для непосчитанного места (v14), `0` больше не означает «начало книги».
- Оценка страниц: `page_estimate` по модели разметки (`markupEstimate`),
  `wholeBookPages`, `countedSpineBoundaryPages`, `roughPages`,
  `chapterEstimate`; открытый вопрос точности — 2 854 против 2 507.
- Примечания: `<body name="notes">` попадают в каждую раскладку среза;
  `PageNoteLayout` (Chapters/WholeBook/Interrupted), `hasLinkedPageNotes`,
  `markPageNotes`; в v14 срез ставит «последнюю страницу текста окна»
  (`lastTextPageBefore`), чтобы возврат не уходил в примечания.

## 7. Открытые дефекты (не закрыты)

1. Поворот после смены раскладки: листание отдаёт неполную страницу; пункт 18
   в [плане](../../FB2_FORK_PLAN.md) остаётся открытым.
2. Окно `[918223, 940904)` — 3 страницы на 22 681 символ (блоки предыдущего
   окна остались `erm_invisible`); признак `fb2-startup-slice-back {page: -1}`.
3. Холодное открытие «Нормы 12» — 36,0 с (`doc_ms 22 172`, promote из
   `position-outside-prefix`).
4. `open-end {failed, opening_interrupted, 54,8 с}` — причины в журнале нет.

## 8. Отображение на контейнерную модель

| Наработка | Судьба | Комментарий |
|---|---|---|
| `BinaryIndex` (диапазоны `<binary>`, CRC-32, structure-first) | **сохранить** | юниты нарезки кладутся в тот же слот; принцип «offsets address the source» сохраняется |
| `BinaryDocument` слоты, `matchesSource`, `saveCache` | **сохранить** | инвалидация и бюджеты переиспользуются 1:1 |
| `fb2BinaryContainer` (`LVContainer` над `<binary>`) | **сохранить** | картинки в юните по-прежнему через него |
| `reader_fb2.cpp` (открытие, превью, примечания) | **адаптировать** | превью и примечания должны адресовать юнит, а не книгу |
| `reader_slices.cpp` (2220 строк) | **выбросить после приёмки** | срезы заменяет окно spine-элементов; держать как аварийный путь за флагом |
| `chapter_layout.cpp` | **адаптировать** | границы глав нужны для нарезки (`<section>` → юнит) |
| `font_checksum.h` | **сохранить** | CRC-32 ключ раскладки не зависит от модели |
| `fb2.css` | **сохранить** | форма юнита должна сохранять стили; спайк проверяет FB2-фрагмент vs HTML-фрагмент |
| телеметрия `fb2-*` | **адаптировать** | добавить `fb2-index {build_ms, units, synthetic_units, cache_bytes, cache_hit}`, `fb2-unit`, `open-window`; старые события срезов уходят |
| позиции (символьное смещение) | **миграция** | смещение → `chNNN.fb2#…` через индекс нарезки; обратная конвертация для отката |
| модель оценки страниц | **сохранить** | считается по юнитам (`spineBytes`), вопрос точности остаётся |
| тесты FB2 (движок, binary-index, cache-session) | **перенести** | они проверяют сохранённые части (индекс, доступ, слоты) и остаются валидными |

## 9. Что обязательно переживёт смену архитектуры

1. **Индекс и его инвалидация** (CRC-32 fingerprint, версии политики,
   `matchesSource`) — это фундамент и для нарезки.
2. **Структура-first сборка** — первый кадр не ждёт декодирования книги.
3. **`fb2BinaryContainer`** — единственный путь картинок в DOM.
4. **Примечания как отдельный поток** (`<body name=notes>`) — в контейнерной
   модели это отдельный spine-элемент, и код `PageNoteLayout` уже готов.
5. **Модель оценки страниц и телеметрия** — числа нужны для приёмки новой
   модели (те же 2 507/2 854 и проценты).
6. **Сценарии устройства** (три сцены, «Норма 12», «Гибридный») — критерий
   приёмки остаётся тем же.

## 10. Где смотреть код

```bash
python3 scripts/prepare_source.py --version beta12     # build/source-beta12
# владельцы слоёв
platforms/beta12/series.json
# проектные и разборные документы
doc/reports/fb2-chapter-cache.md          # контейнерная модель
doc/reports/beta12-run-cf93698d.md        # разбор прогона, где видны срезы
doc/reports/beta12-device-check-2dfd5711.md
```

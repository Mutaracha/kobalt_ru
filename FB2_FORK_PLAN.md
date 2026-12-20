# kobalt_ru — актуальный план работ

Единственная активная очередь. Решения: [doc/fork-decisions.md](doc/fork-decisions.md).
Исторические pending/blocked вынесены в [срез прежнего плана](doc/archive/beta11-plan-before-device-acceptance.md)
и не являются текущими блокерами.

Группы документации: beta12 — активна (`doc/reports/`, `doc/reviews/`);
beta10 и beta11 — в [архиве](doc/archive/README.md)
([`beta10/`](doc/archive/beta10/), [`beta11/`](doc/archive/beta11/)).

## Состояние

- **Серия beta12** — 7 патчей 010→070, upstream `288a2bdb…`,
  все ready, SHA-256 в [series.json](platforms/beta12/series.json).
  CI зелёный по трём линиям (audit, desktop fork tests, qt5 device package);
  кодовая верификация против beta11 — [отчёт](doc/reports/beta12-fork-verification.md).
- **Устройство** — прогоны на beta12-сборках идут, крашей verify-потока нет
  (см. закрытые задачи); локальных cmake/qmake/docker нет, сборка только в CI.
- **Архив и переносы** — манифест [material-moves.json](doc/archive/material-moves.json),
  проверка: `python3 doc/tools/check-materials.py` (см. примечание в конце).

---

## Активная очередь

Порядок: приёмочные гейты → комиксы (фаза 2 roadmap) → производительность →
документация. Каждый кодовый пункт — патч → CI → device-гейт там, где
поведение видно пользователю. Подробные описания — после таблицы.

| № | Задача | Куда | Приёмка |
|---|---|---|---|
| 1 | **D12 device-гейт** — тапы и выделение на двухстраничном комикс-развороте | 020 (CI ✓ `45afa410`) | на устройстве смещение `viewportWidth/4` исчезает, одиночные страницы (`singleComicRect`) не задеты |
| 2 | **Гейт 7 — return title** возврата из чтения | 030 (CI ✓ `f94fb3cf`) | на устройстве заголовок возврата рисуется и выглядит как beta11 (`paintReturnTitle` + `wordmark_pixels`) |
| 3 | **Гейт 8 — шрифты после смены font identity** | 020/060 (CI ✓ `c7aa20ee`) | на устройстве после crc32-смены identity шрифты применяются, кэш инвалидируется префиксом `kobalt-system-crc:` |
| 4 | **Комиксы 2.2 — кэш композита разворота** | 020 (`engine_document_comics.cpp`) | сначала замер доли paint на смену страницы; при заметной доле — кэш готового композита с инвалидацией по смене страницы/настроек; paint/FPS и память (бюджет на две страницы) не хуже базы |
| 5 | **Комиксы 2.3 — decode в режиме разворота** | 020/040 (shared decoded cache 16 МиБ) | проверить budget-границы под двойной спрос spread; при необходимости — bounded decode только для spread-пути; память на тяжёлой комикс-книге без eviction-деградации |
| 6 | **Комиксы 2.4 — тап-геометрия после D12** | 020 (`comicImageRects`) | micro-opt кэша rects на тап — только если профилировка покажет заметную долю; не оптимизировать вслепую |
| 7 | **D7 — канонизация standby-reason** | документация/тулинг | принять словарь upstream (`engine`, `book-opening`, `storage-drain`, `sleep-view`, `shutdown`, `idle`, `nickel`, `recent-touch`, …) как канон в форк-документации и telemetry-ссылках либо добавить mapping old→new в анализ-тулинг; поведение не меняется |
| 8 | **Attribution 090 — README + About** | новый патч 090, README, 030 (`fork_about.cpp`) | notice о форке вверху README, ссылка на upstream Kobalt, идентификация форка на About-экране по «Rules for forks» upstream `288a2bd`; CI |
| 9 | **B11-HYBRID-DEVICE — чеклист Hybrid** | device (user-side) | счётчик до/после adoption, TOC jump, поздний source search, ручные границы основного текста, сохранение позиции; чеклист — [хендофф](doc/archive/beta11/beta11-run118-combined-device-handoff.md) |
| 10 | **Separated large-book preload — device check** | device (user-side) | отдельный прогон separated preload; ordinary preload его не заменяет |
| 11 | **п.9 — FB2 performance по измерениям** (roadmap 1.2/1.4) | 020/040/050 | работа по доминирующей фазе opening-phases/index, буферы и кэши; prefix tuning/saved-middle — только по измерению или запросу; замеры на тех же книгах, RSS/бюджеты, регрессионные тесты кэша |
| 12 | **U11-FONT-CACHE — сверка документа и реализации** | документация | сверить [upgrade checklist](doc/archive/beta11/patch-series/beta11-upgrade-checklist.md) с переносом beta11 и font identity; без автоматического нового исправления 030 |
| 13 | **B11-UI-DETAILS — точечная проверка** | device (по запросу) | длинные RU-строки, EN/RU имена стилей, About/font экраны — только точечно при необходимости; blanket-приёмка не объявляется |

### Описания задач

**1. D12 device-гейт (комиксы 2.1).** Формула `comicOffset` возвращена к
beta11-виду при re-target (`viewportWidth/4` больше не смещает hit-test),
CI зелёный. На устройстве: открыть комикс-книгу в развороте, тапнуть по
изображению и выделить текст — попадание совпадает с видимым элементом;
одиночные страницы работают как раньше. Это гейт для запуска пунктов 4–6.

**4–6. Комиксы фаза 2.** `paintComicPage` на каждый вызов создаёт свежий
`QImage layer` и композитит обе колонки (`engine_document_comics.cpp:131`).
2.2: замерить долю paint на смену страницы/перерисовку; при заметной доле —
кэш готового композита с инвалидацией по смене страницы, comicsMode, dark
mode. 2.3: spread читает две страницы одновременно — проверить shared
decoded cache (16 МиБ) и budget под двойной спрос, при необходимости
bounded decode только для spread-пути. 2.4: `comicImageRects`
пересчитывается при paint — кэш rects на тап делать только по замеру.

**7. D7 (slоварь standby-reason).** Beta12 restructure `canSuspend()` в
upstream-форму (`standbyBlocker()` + `canSuspend(bool)`); форк-хук
`recordSuspendDecision` живёт, но пишет upstream-имена — прежний словарь
beta11 (`engine-busy`, `opening`, `drain…`) исчез, появились `nickel`,
`recent-touch`, `scenario`, `sleep-snapshot`. Гейт логики не менялся;
задача — документационная: обновить канон в форк-документации/ссылках
телеметрии либо добавить mapping в анализ-тулинг. Подробности —
[D7 в отчёте верификации](doc/reports/beta12-fork-verification.md).

**8. Attribution 090.** Upstream `288a2bd` («Rules for forks») требует:
другое имя приложения (есть — `kobalt_ru`), notice о форке вверху README,
идентификацию форка на About-экране, ссылку на upstream. В beta12 src
attribution нет (`fork_about.cpp` из патча 030 нужно сверить с раскладкой
About beta.12), README notice не написан. Новый патч 090 + CI.

**9–10. Устройственные чеклисты (user-side).** B11-HYBRID-DEVICE —
пять пунктов Hybrid-аудита в одном прогоне (см. таблицу); separated
large-book preload — отдельный прогон, т.к. ordinary preload его не
покрывает. Обе — за пользователем, не блокируют кодовую работу.

**11. п.9 производительность FB2.** Данные последних прогонов на большой
книге (I18, 212 МиБ raw): cold index scan ~7.4–9.5 с (content 3.3 с,
io 0.02–1.7 с), фоновый verify 33–39 с, decode в открытии ~14.8 с
(159 МиБ), warm reopen 80 мс (cache hit). LUT-классификатор не ускорил
content (3323–3350 мс) —瓶颈 ~15 нс/байт, не во ветвлении. Работать по
доминирующей фазе opening-phases/index: инструментация
`reader-refresh-phase` / `appearance-resize-timings` уже в патче 030 —
следующий прогон даёт фазовые числа; решения по буферам/кэшам и
prefix tuning — только после замера.

---

## Отложенные расширения (не в очереди)

- saved-middle, секционная FB2-модель, prefix tuning — кандидаты после
  закрытия B11-LARGE-FB2; ленивые binary, bounded image decode/cache —
  [границы](doc/archive/beta11/beta11-large-fb2-roadmap.md).
- corpus/stress/multi-column матрица — только по конкретному дефекту.
- EPUB-counter и freeze-наблюдения — нужен воспроизводимый сценарий.
- Ввод номера страницы книги, R10 — возможные расширения, не обещанный
  следующий этап.
- UX 2.5, фаза 3 (словарь/CSS/TOC) — только по отдельному запросу
  (вне очереди); EPUB — upstream ownership, Qt6 — one-off, переводы —
  по approval workflow.

---

## Закрытые задачи — финальные результаты

### Краши verify-потока (6ae3294, 4a69e10) — закрыто

- **6ae3294** — verify-поток делил состояние с reader (lease/error).
  Фиксы `09b910b` + `4a69e10`: `verifyMain(shared_ptr lease)` с клоном в
  beginVerify, canary `0x4B314F42` → событие `fb2-binary-document-integrity`,
  nice10 через `setpriority`, LUT-классификатор, тесты T1–T3 (churn/handoff/close).
- **4a69e10** — dangling-захват `[&job]` в cancelled-пробе
  `opening_job.cpp:122`: копия уходила в verify-поток и вызывалась после
  смерти opening-фрейма (мусорный `SourceLease* = 0x13c0` → SEGV на
  `atomic<End>::load`). Фикс `15e1ccf`: захват по значению
  `[lease = job.lease] { return !lease || lease->revoked(); }`, тест T4.
- **Устройство (прогон `15e1ccf`, логи `e3633bd`, книга I18):** 4 сессии
  без крашей и без canary-событий; verify 39.2 с завершился и сохранил
  индекс (`verify_error: 0`, `saved: true`); переоткрытие — cache hit
  80 мс, verify skipped; закрытие во время verify — чистая отмена
  (`verify_error: 3`, `saved: false`), процесс жив.

### Большое открытие FB2 (п.1) — закрыто

Structure-scan отделяет ranges от payload-decode, decode уходит в фоновый
verify (патч 070). Устройство: cold 26 705 мс / after-evict 39 721 мс /
warm 348 мс. Тесты п.1 (wait-паттерны, engine) зелёные в CI.

### Комиксы: поворот и задержки открытия/закрытия (v1–v4) — закрыто

Обе задержки устранены и приняты на устройстве (логи `b649aa8`):
комикс-открытие 3053–3065 мс (было 8440–8530), `model_load` 113–150 мс
(был 5231–5290), закрытие +23…+42 мс (было 3697/3913 мс). Удержание
placeholder при ротации, retained-кадры в одном слоте, release whole-book
count — фиксы `3472fd1`, `1ebc348`, `ea617f6` и др.

### Дефекты device-приёмки 16.12 и полировка — закрыто

N1–N3 (`8824b3a`), полировка строки/счётчика/языка (`5fcee36`) — приняты
на устройстве; Н1 (маркер языка) — принято; Н3 — подтверждено диагностикой;
Н5 (номера в оглавлении при расчёте) — `54ca6e78`, принято; Н4 перерос в
замер пункта 11.

### Ремедии плана, пункты 1–8 — закрыто по CI

D12-формула (`45afa410`), D13-гейты поиска (`87193802`), desktop-линия и
lifecycle-тесты (`a08266a3`), guard'ы обновления (`76548a90`),
statusToggle/кнопки (`ef68a1d0`), кнопки darkTheme/comics (`6287fc95`),
return title/displayName/annotationActions (`f94fb3cf`), crc32 identity
(`c7aa20ee`) — audit+desktop+qt5 зелёные. Device-приёмка пунктов 5–6
пройдена; гейты пунктов 7–8 — в активной очереди (№2–3).

### Beta12 re-target и D1–D13 — закрыто, кроме D7 и Attribution

Retarget на `288a2bdb`, line-parity 33 файла, 0 residual
([отчёт](doc/reports/beta12-fork-verification.md)); 12 из 13 findings
закрыты ремедиями выше; открыты D7 (№7) и Attribution 090 (№8).

### Большая FB2 (B1–B5), слои 055–062, run118 — закрыто

B1: latency hiding отклонён, хеш переписан 066b/072 — cold 47.7→38.6 с;
B2 fixed (069), B4/B5 приняты (067/070), B3 не воспроизводился;
приёмка A1–A6 PASS (`5448778b`). Полный разбор —
[срез плана](doc/archive/beta11-plan-large-fb2-closed.md).

### Сноски, сон, patch-only, переводы — закрыто

Нижние сноски FB2 — device-приняты (реализация 100079); автоматический
standby — больше не воспроизводится, подтверждено прогоном (D12-решение);
patch-only/registry/перенос материалов — CI verified (beta10 CI47335035873,
beta11); переводы beta9→beta10 и полный EN/RU аудит — приняты (D09/D10).

### Решения, снятые с очереди

- **UI open ×1.3** — метод открытия UI не менять (решение 17.12);
  дальнейшие доработки только движком.
- **Хэш-дисциплина KFB2IDX1/CRC-32** — format-magic не менять, миграций нет.
- **Откат счёта «три перелистывания»** — поведение восстановлено по
  решению пользователя; инструментация фаз остаётся для п.11.

---

## Правила продолжения

Three-turn/quiet gate, ручной сон, безопасное сохранение, EPUB upstream
ownership и пользовательские данные сохраняются. Новая работа — по
активной очереди или новому дефекту, не по pending из архивного журнала.
Проверки, закрытые пользователем (поиск, сноска+возврат, позиция FB2,
перезагрузка, USB), не перепроверяются без нового воспроизведения.
При совместимом Bootstrap и неизменном payload основной пакет — малый
reader-library overlay.

**Примечание по валидации:** `python3 doc/tools/check-materials.py`
из корня; в текущем окружении папка `test & diagnostic/` (payload старых
сборок) отсутствует — чекер падает на ней независимо от правок документации;
проверка ссылок выполняется отдельно (новых битых ссылок нет).

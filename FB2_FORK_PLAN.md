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

**Следующее действие:** правки патчей по proposed remedies из отчёта —
приоритет D12 (020, одна строка) → D13 (020, гейты поиска) → D1/D2/D3/D5/D6
(030) → D4 (060) → D10/D8 (060/desktop-линия). Каждый remedy — отдельный
коммит патча с CI; D12 и D5 требуют device-проверки (комикс-tap, return
title). Отдельно — остаток crc32-задачи (`kobalt-system-crc:`, 020) и D13
как порт патча 064 (pre-full search block). Attribution 090 не начат.

Предложение по развитию FB2 и режима комиксов (фазы 0–3: корректность →
производительность → фичи; статус **proposal, не одобрено**) —
[beta12-fb2-comics-roadmap](doc/reports/beta12-fb2-comics-roadmap.md).
Пункты включаются в работу только после выбора пользователя и решения в
[doc/fork-decisions.md](doc/fork-decisions.md).

**Блокеры:** device-приёмка не начата; desktop CI-линии для beta12 нет (D8) —
fork-тесты не бегут; локальных cmake/qmake/docker нет, сборка только в CI.

**Валидация:** offline — scripts 6 OK, patch-series 15 OK + 1552 runtime
identical, en/ru 2123/2123, `git diff --check`. Незапущено: нативная/Qt5
сборка локально, lifecycle/desktop/fork-тесты, device-проверки D12/D5/D13.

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

**B11-LARGE-FB2 — device-приёмка закрыта.** B1: latency hiding отклонён
после тестирования как сложный в отладке, расчёт хеша переписан — 066b/072
PASS; B2 FIXED (069);
B3 REPRODUCED but не воспроизвёлся в последних прогонах (071 diagnostics готов);
B4 ПРИНЯТ (067); B5 FIXED preventive (070). 072/066b PASS — cold open −9.1с.
Device disk-index and parsed-cache reuse confirmed; A1–A6 PASS, turns/TOC/position/cancel/close/smoke/preload приняты.
[Вердикт Block A](doc/archive/beta11/beta11-run118-blocka-verdict.md).
Слой055 подключает local raw FB2 >32MiB к отделённой XML-структуре и seekable
#id image access; shared decoded cache16MiB, source-generation guards и preview.
Raw file recognition до256MiB; EPUB/глобальные64/32MiB budgets и Hybrid tuning прежние.
[CI47421503215](https://github.com/Mutaracha/kobalt_ru/actions/runs/47421503215),
runtime6159b5e707ff61ae155082ea9d570b04ee369ded / build100096: все4 jobs PASS.
Исходный203MiB FB2:1728 pages,55 chapters,11452ms incl1185ms inspection,
Linux process peak RSS75172KiB (~73.4MiB). Это реальный host reader, не только index.
Page/cover/text/pixel parity, preview/#id, seek/cancel, mutation, cache eviction,
fresh/rebind и parsed-cache/position reopen tests PASS; локально SHA/export9,
source/test/CMake parity и19 beta11 +6 scripts PASS.
[Результаты, ссылки на пакеты и ограничения](doc/archive/beta11/beta11-fb2-reader-integration.md).
Устройство, upload3460536/runtime6159b5e7: пользователь подтвердил открытие,
обложку и фоновый подсчёт. Диагностика: первый запуск70.312s (Hybrid prefix),
повторный91.137s (saved position → whole layout); оба cache miss и saved=false
при закрытии. Найден конфликт normal close/cancelSource → BinaryDocument.valid
→ resourceError → отказ cache save; текущий native test сохранял с active lease
и не проверял реальный session close. [Разбор устройства](doc/archive/beta11/beta11-large-fb2-device-3460536.md).
Реализован кандидат056: metadata-only checkpoint после Cancelled для неизменного
source; Revoked/changed/poisoned остаются запрещены, binary read не возобновляется.
Добавлен реальный separated ReaderSession close/save/reopen regression и проверки
cancelled read/revoked save. Локально SHA/export10 +19 beta11/6 scripts PASS;
**native/Qt5 CI47432668188 PASS** (717add33/build100097), device close/cache reuse подтверждены03ed6e6.
Реальный session close/cancel/save/new-session cache-hit test прошёл; старый
cancelled read остаётся запрещён, Revoked save запрещён.
[Изменение и границы](doc/archive/beta11/beta11-fb2-close-checkpoint.md).
Device03ed6e6: saved=true (2/1ms), оба завершённых открытия model_cache_hit=true;
layout принят. Total72196/62501ms; первое включает interrupted attempt и не cold.
Повтор: ~37.7s resource/index +11.2s inspect, pagination11ms.
[Разбор и границы принятия](doc/archive/beta11/beta11-fb2-device-03ed6e6.md).
in progress:058 заменяет process-only057 persistent disk metadata-index для
реального close Kobalt/new launch. Один sidecar2MiB accounted/4MiB encoded,
атомарная запись, bounded corruption fallback, full source SHA при новом lease.
Ускорен Decoder: bounded output buffer вместо per-byte QByteArray append.
Cache-aware подготовка выполнена до readability probe, который иначе строил бы
индекс раньше передачи cache path. Локально12-layer parity +19/6 PASS;
native/Qt5 CI47443428994 PASS (4ffca513/build100101). Original host index
cold5299/warm1192ms, metadata654567B; subprocess persistence/engine cache-hit/
mutation/corruption/empty/IO tests PASS.
[Механизм и проверки](doc/archive/beta11/beta11-fb2-persistent-index.md).
Device f17c339: два успешных открытия61481/36084ms, index31510/11266ms,
metadata_reused=false/true, model cache hit и saved=true/1ms оба раза.
Disk reuse подтверждён; успешная пара в одном startup epoch (не утверждать
новый OS process между ними). Ещё два background preload ready=false с index
elapsed0ms/generic readable error и одно cancelled opening; причина мгновенного
отказа пока не установлена. [Разбор](doc/archive/beta11/beta11-fb2-device-f17c339.md).
in progress:059 исправляет подтверждённый source defect preload: keyless
localResourceFactory не получал уже вычисленный OpeningJob fingerprint.
Добавлен optional inspection bind до readability/binary probe; чужой endpoint key
отклоняется, full-byte verify/lease guards остаются. Реальный ReaderSession test
cold/warm через preload factory + normal endpoint; диагностика точного reject.
Локально13-layer SHA/export parity +19/6 PASS;
native/Qt5 CI47513951413 PASS (3bdb6d4e/build100102); device preload pending.
[Контракт и проверки](doc/archive/beta11/beta11-fb2-preload-inspection.md).
Device ee4aaae: обычный FB2 preload ready=true/1157ms, но574661B/76 chapters
и без binary-index event — не считать проверкой separated preload оригинала.
Оригинал: total40099/36068ms, оба disk binary + model cache hit, saved=true/9,1ms;
rejection пуст, failed open-end нет. Повтор фактически прежние36s, не новое ускорение.
[Разбор и границы](doc/archive/beta11/beta11-fb2-device-ee4aaae.md).
in progress:059a убирает первый лишний raw FB2 full hash в Kobo endpoint/preload
preflight: explicit ForWorker API только распознаёт<=64KiB заголовка; OpeningJob
полностью инспектирует/hash до cache/layout, binary full verify тоже остаётся.
EPUB/unknown остаются eager с protected checks; прежний eager API не изменён.
Добавлены bounded probe/protected decoy и source replacement после probe tests;
реальный ReaderSession использует новый endpoint. Локально14-layer parity +19/6 PASS;
scoped CI47520644194 (run104, b496c295) все4 PASS; host original reader11502ms,
endpoint eager1200/deferred0ms, index cold5396/warm1195ms — не device timing.
Первый прогон47519947317 упал только на setup нового observer test, fixed test-only.
Device timing pending; overlay reader-library6978950B из run104, device unverified.
[Механизм и границы](doc/archive/beta11/beta11-fb2-worker-preflight.md).
in progress:059b вводит общий authorized generation для оставшихся двух full
passes: worker inspection фиксирует identity хешированного дескриптора (dev/ino/
size/mtime/ctime + stat(path), до и после hash); warm binary reuse пропускает
повторный full re-hash только при точном fingerprint + identity match, иначе
полный verify как раньше. Revoke/cancel/lease/valid guards не меняются.
Добавлены generation fallback/stale-source tests, реальный ReaderSession warm
skip и ORIGINAL_AUTHORIZED opt-in. Локально15-layer parity +19 beta11 PASS,
6 scripts PASS на pristine shadow (в worktree два старых dirt-failure);
scoped CI47531158607 (run107, d2e1349) все4 PASS; host index warm1411ms,
authorized warm12ms skipped=1 — не device timing. Два первых прогона упали
только на test-only issues (link Publication, stale test identity), fixed.
Device4316077 (d2e1349, source_modified=false): два тёплых foreground открытия
оригинала total16682/13908ms, binary110/118ms verification_skipped=true,
metadata_reused, rejection пуст; worker directory ~11-12s остаётся единственным
полным проходом. Model cache hit, reasons0/rejected0, saved1ms оба раза,55 глав,
432 pages, page3, RSS max179184KiB без pressure. Пара в одном процессе, но
первое открытие переиспользует допроцессный sidecar со skip. Остаются: turns/TOC
навигация оригинала, separated preload на059b runtime, cancelled opening.
Бонус: в том же логе separated preload оригинала ready=true/25.5s на3bdb6d4e —
первое подтверждение059 на устройстве.
[Разбор и границы](doc/archive/beta11/beta11-fb2-device-d2e1349.md).
in progress:059c чинит логирование по4316077 без изменения поведения:
error_code резолвится и по локализованному тексту (иначе RU всегда unknown),
у nickel-recent-book появляется reason busy/rejected. Qt5/Qt6 адаптеры
синхронны. Тесты: strings-locale (идёт в beta11 CI), diagnostics mirror,
pewter.progress с fake options connectionFails/recentFails. Локально16-layer
parity +19 beta11 PASS (scripts 4/6, два известных dirt-failure); scoped
CI47543705557 (run108, a2113ba) все4 PASS. Overlay reader-library6981429B +
candidate48471260B из run108, device unverified.
[Механизм и границы](doc/archive/beta11/beta11-fb2-diagnostic-reasons.md).
b/c анализ готов: worker hash ~11s идёт без прогресса (единственный Content
100 после), шкала Content занимает 0–3% бара — выглядит frozen; preload
покрывает только last-book и гоняется с asset check на старте. (c) требует
замера: read/hash split в opening-phases, diagnostic-only, следующим слоем.
Следующий шаг: согласовать (b) UI-границы и (c) instrumentation; затем
acceptance checklist + smoke малых книг на сборке run108.
in progress:059d несёт согласованное: (c) read/hash split в opening-phases,
(b1) Content прогресс сквозь worker hash по существующему marshalled пути,
(b2) подпись opening.verifying «Verifying your book» / «Проверка книги»,
scope Content-only, окно Content не тронуто. Новых виджетов/раскладки нет,
только существующий hint. Тесты: local-resources прогресс/split/reset (идёт
в beta11 CI), loadingScreens caption assert без новых капч (full suite).
Локально17-layer parity +19 beta11 PASS + strings parity1935; scoped
CI47548803875 (run109, 9e84d08) все4 PASS. Overlay reader-library6981273B +
candidate48470868B из run109; device check FAILED, диагноз записан.
[Механизм и границы](doc/archive/beta11/beta11-fb2-opening-feedback.md).
Device итог (лог 4a9c87f: 4 GUI-открытия + 1 headless-прогрев preload после
ребута): (c) split нулевой — баг единиц (restart() отдаёт мс, код делит на
1e6); (b2) подписи нет — гонка !hint на deferred-пути + защёлка delayed +
перезапись таймером на 4с; (b1) пересмотр — opening-stage по дизайну пишет
только смену стадии/100, а STAGE 0 100 во всех 4 открытиях доказывает
доставку, окно 0–3% заморожено. [Разбор](doc/archive/beta11/beta11-fb2-device-9e84d08.md).
По решению пользователя 059e меняет объём: стандартное поведение полосы и
хинта возвращается, подпись opening.verifying и Content-колбэк откатываются;
из плана берутся фикс единиц мс и регресс-тесты. 059e: 12 файлов, патч 15304B
sha 40b9e5ba, 059e prepared (18 слоёв); первая ревизия суммировала per-chunk
restart()-мс и обнулилась на быстром Linux-раннере CI — замена на накопление
nsecsElapsed с одним делением; parity свежего экспорта с runtime —
только provenance; strings parity 1934/1934; scripts 4/6 (2 известных dirt
FAIL), patch-series 13/15 (2 env ERROR вне scope: нет объекта 1796a32, чужой
текст workflow-гейта).
[Механизм и границы](doc/archive/beta11/beta11-fb2-opening-standard.md).
Scoped CI47556562943 (run110, 57c7925) все4 PASS — первая ревизия 97cd004
падала на Linux нулевым сплитом 4MiB-теста (truncation fix выше). Overlay
reader-library6977841B + candidate48467717B из run110, device unverified.
[Handoff и чеклист](doc/archive/beta11/beta11-run110-device-handoff.md).
Device итог (лог 3389637): сплит ненулевой — read 325–1028мс (прогрев кэша),
hash ~10.9–11.3с стабильно, сумма ниже directory на 27–40мс (внетаймерный
head/identity/hex по прогнозу). Вердикт: CPU-bound ~97%, цель — SHA-путь.
Preload ready=true/13616мс на 059e-рантайме (pending 059b-preload закрыт на
новом рантайме); BINIDX skipped x3, регрессий нет; варнинги только
Nickel-семейства. Smoke малых книг в логе нет — остаётся открыт.
[Разбор](doc/archive/beta11/beta11-fb2-device-57c7925.md).
Следующий шаг: решить слой по CPU-вердикту (SHA-путь vs latency hiding) +
добрать smoke малых книг; turns/TOC/cancel открыты. [Закрыто: latency
hiding отклонён после тестирования как сложный в отладке, SHA-путь
реализован 066b/072 — cold open −9.1с, smoke малых книг PASS (Block E);
в beta12 хеш переведён на CRC-32 — см. чекпоинт beta12.]
Согласовано 2026-12-05: RU about.by_author → «Nico Verbruggen», подпись
«Сделано с ♥ Nico Verbruggen» (EN апстримный без изменений, авторство
сохранено); implementation — вложением в следующий runtime-слой, не отдельно.
in progress:059f несёт identity-gate по CPU-вердикту (~97% hash): пропуск
raw-FB2 хеша при совпадении checksummed-записи {identity, fingerprint}
(`<cache>.fb2-fingerprint`, 168B, atomic, best-effort); любое сомнение —
полный хеш как раньше, adopted fingerprint по-прежнему ключует все кэши, а
чтения остаются SHA-verified (остаточный риск — громкий отказ, не порча).
Вложена согласованная строка About. Тесты: model gate-блок на реальных файлах
(cold/warm/mutate/corrupt/heal/no-path, без таймингов) + обновлённый
approved-copy assert; десктоп без изменений, галерея не тронута. Локально:
19-layer parity + strings parity1934/1934; scripts4/6 + patch-series13/15
(те же известные FAIL/ERROR).
[Механизм и границы](doc/archive/beta11/beta11-fb2-identity-gate.md).
Первая ревизия не скомпилировалась (лишний `}` в inspectSource, run111 оба
билда красные) — исправлено той же ревизией патча; brace-balance по 4 файлам
сошёлся. Scoped CI47561901221 (run112, b46a8fd) все4 PASS. Overlay
reader-library6978025B + candidate48468131B из run112, device unverified.
[Handoff и чеклист](doc/archive/beta11/beta11-run112-device-handoff.md).
Следующий шаг: device gate-hit (cold→warm, reused=true, малый directory_ms),
About-скрин, добивка smoke малых книг.
Device итог (лог 5036699, 3 диагностики): gate cold→warm PASS — большая книга
12437мс/false → 0–1мс/true (открытие ~18с → ~0.4с), обычная FB2 88мс/false →
0мс/true, EPUB всегда dir=2мс. Вопрос пользователя разобран: повторный хеш
большой книги после обычной FB2 — предсказанный single-slot eviction (запись
одна на все книги, 10:52:07 перезаписала слот); «быстро после ребута» — заслуга
невидимого хеша в preload (10:51:14–10:51:29), сам рекорд ребут как совпадение
не пережил: файл на месте (layout cache_hit + код миграции ничего не трёт),
расходится mount-нестабильная часть identity (ino/dev на FAT). Два механизма —
один переходный хеш каждый, оба fail-closed. Расчёт страниц — отдельный фоновый
проход, на тёплых ~в 10 раз быстрее. Smoke малых книг PASS на переименованных
in-git фикстурах; edit re-hash и About-скрин не покрыты.
[Разбор](doc/archive/beta11/beta11-fb2-device-b46a8fd.md).
Кандидаты в следующий слой (не решено): per-book слоты записи; boot-stable
identity без ino/dev (trust change — только по согласованию); оба сразу.
Согласовано: оба сразу идут слоем 059g (16 слотов + stable identity
size/mtime/ctime; fail-closed сохранён, per-read SHA на месте); trust change
принят. Параллельно заказан разбор пересчёта страниц малого FB2 после
рестарта: вердикт — open logic, не display. (P1) retained-переоткрытие теряет
готовый фоновый full_ (key/size flip между close-save и следующим open;
сброс только через prepareFullDocument, точный flipper — за инструментом:
лог fullKey_/key/size/по полям на openRetained+reset) — каждый reopen
перестраивает whole book и показывает Расчёт…. (P2) холодный open после ребута
мимо parsed-кэша (репарс 7200мс + пересчёт 142мс) при доказанно стабильном
имени файла (все входы CRC сверены) — парадокс без писателя между; нужен
дамп .cache с устройства (имена/crc/flags/REND_PARAMS). Попутно: баг wasted
restyle в updateAppearance (`styled` всегда true при normalize_text_colors) и
латентный main/build split по dom_version при будущем bump CURRENT.
[Разбор](doc/archive/beta11/beta11-fb2-recount-rootcause.md).
059g в CI: три красные итерации подряд — тест считал суффикс 18 вместо 17
(magic number, теперь длина от литерала), локал `slots` конфликтовал с Qt
keyword-macro (переименовано в slotDir/slotArea), const QDir против
неконстантного remove. Scoped CI47647656927 (5ff7573) все4 PASS, overlay
reader-library6984044B + candidate48473295B из run113.
[Handoff и чеклист](doc/archive/beta11/beta11-run113-device-handoff.md).
Следующий шаг: device multi-book no-eviction + post-reboot gate-hit.
Диагностика 8be07b3 (папка 5ff7573): устройство молча осталось на b46a8fd —
проверки 059g НЕ выполнены; лог лишь дважды подтверждает поведение 059f
(eviction + промах после рестарта) и уточняет P2 (большая книга parsed-кэш
после рестарта взяла — P2 не универсален).
[Вердикт](doc/archive/beta11/beta11-fb2-device-5ff7573.md).
Заказан переезд fb2-кэшей в `.adds/kobalt/userdata/.cache` (= documentCache()
на Kobo) + удаление их настройкой очистки: слой 059h. Оба файла внутри `.cache/`:
слоты fingerprint по хешу пути (16, v2 без изменений) + новые послойные слоты
индекса по fingerprint (4 шт — индекс ~0.5MiB, бюджет осознанно мал), общий
newest-first prune, разовый sweep legacy-соседей; writer создаёт директорию.
CREngine там безопасен (трёт только неиндексированные *.cr3 — проверено по всем
точкам удаления, stale-комментарий про владение исправлен). Evict одной книги
удаляет её два слота (путь из identity `file://`, fingerprint из ReadingBook),
clear всех — снос директории + sweep legacy; событие evicted получило fb2_removed.
CI: одна красная итерация — entryList без QDir::Hidden пропускал dotfile-legacy
(взято из прецедента reader_debug). Scoped CI47692477423 (bf8eddc) все4 PASS,
overlay reader-library6987535B + candidate48477064B из run114.
[Пошаговая инструкция с подготовкой](doc/archive/beta11/beta11-run114-device-handoff.md).
Следующий шаг: device по шагам 0–6 (начиная с проверки сборки!).
Проверка 059h (лог 39e3dc9, рантайм bf8eddc подтверждён): no-eviction PASS
(большая после малой — dir 4мс/true), оба evict PASS (fb2_removed 2/0),
послойный индекс PASS (reused везде тёплом, 109мс против 31.5с), clear-all PASS
(.cache снесён, дамп подтверждает). FAIL шага 3: gate после ребута мимо
(полный rehash 11.3с при целых parsed/index — stable identity 059g на
устройстве не пережила ребут; prime-подозрение — дрейф mtime/ctime меток
через маунт, дальше дешёвый no-open дамп, затем miss-инструмент).
Бонус: P2 воспроизведён БЕЗ ребута (open 3 мимо parsed-кэша через 49с после
save, gate при этом hot) — механизм внутрипроцессный: clobber общего .inx +
purge неиндексированных (в дампе 8be07b3 как раз 1 entry) либо flip имени
save/lookup по dom_version (латентный баг, возможно живой). Нужен mid-check
дамп .cache без очистки.
[Вердикт](doc/archive/beta11/beta11-fb2-device-bf8eddc.md).
Следующий шаг: device-ран без новой сборки (reboot→no-open дамп→open→дамп +
mid-check дамп после шага 2), затем диагностический miss-инструмент.
Готов пошаговый run115 без новой сборки (устройство на bf8eddc): фаза A —
reboot→no-open дамп→open→дамп (дрейф vs удаление gate-записи), фаза B —
mid-check дампы вокруг large→small→large (clobber .inx vs flip имени).
[Инструкция](doc/archive/beta11/beta11-run115-device-handoff.md).
run115 разобран (дампы 7fe3e4d, оба старта bf8eddc): фаза A — ДРЕЙФ
(метки -10800с ровно через ребут-1 при целой записи, удаление исключено:
evict-событий в фазе ноль), шаг одноразовый (ребут-2 чистый, dir 13мс);
оба A5 быстрые, т.к. ручные тапы шли после авто-preload (8с, 0 input),
который и поймал промах 15.9с — DUMP-2 обоих циклов post-preload.
Фаза B — CLOBBER+PURGE (B4 без large .cr3, inx на 1 записи малой;
B5 25.6с при gate+index hit — P2 с послойным разделением).
[Вердикт](doc/archive/beta11/beta11-run115-device-verdict.md).
Следующий шаг: TZ-иммунный gate (vfat-метки ненадёжны через ребут);
ребут-тесты — с учётом preload; parsed multi-book — отдельно, engine.
Слой 059i: TZ-иммунный gate (v3-записи KFB2FP03 с head/tail-сэмплами 64KB,
heal равного часового сдвига обеих меток с перезаписью под живые штампы,
fingerprint_healed в opening-phases, контракты: квант ±, правка мимо,
v2 мимо, детерминизм). Реализация done, CI verification done
(47707568613 все4 SUCCESS, overlay 6979799B + candidate 48469930B),
device acceptance in progress.
[Решение D13](doc/fork-decisions.md).
[Приёмка run116](doc/archive/beta11/beta11-run116-device-handoff.md): P3-ребут
быстро (heal виден по fingerprint_healed), P4 USB-remount, P5 gate-hit.
run116 разобран (дамп 45cf28d): PASS — P2 458мс exact-hit, P3-preload 3.5с
reused+healed (дрейф −3ч закрыт), P5 gate-hit; P4-долгота (3.5с) — холодная
модель движка при gate-хите, не gate. [Вердикт](doc/archive/beta11/beta11-run116-device-verdict.md).
Слой 061: телеметрия gate-решений (fingerprint_compared/drift_mt_s/drift_ct_s/record
в opening-phases; v2/none/invalid различаются, промахи по-прежнему fail closed).
Реализация done, CI 47839572696 все4 SUCCESS, run117 PASS (телеметрия везде,
пойман heal +10800, stale-inx закрыт хитом).
[Решение D14](doc/fork-decisions.md). [Вердикт](doc/archive/beta11/beta11-run117-device-verdict.md).
Слой 062: фазовая телеметрия импорта (062-fb2-import-telemetry): binidx
разложен в fb2-binary-index (index_cache/verify/build_ms, build scan/xml,
index_save_ms), ленивый decode — счётчики в resource statistics, фазы
модели скопированы из движка в opening-phases (model_prepare/parse/paginate_ms;
движок уже меряет DOM/Render — новых таймеров модели нет).
Реализация done, CI 47880287486 все4 SUCCESS, приёмка run118 pending.
[Замер run118 + hybrid](doc/archive/beta11/beta11-run118-combined-device-handoff.md).
[Решение D15](doc/fork-decisions.md). [Скоуп](doc/archive/beta11/beta11-062-import-telemetry-scope.md).
Separated large-book preload device check остаётся отдельным, ordinary preload
его не заменяет.
057 не считать подходящим device fix. Общая задача пока не done.
Остальные картинки/TOC navigation/exact saved position/cancel — ещё не приняты.
Старые unrelated crashes рассмотрены [отдельно](doc/archive/beta11/beta11-separate-crashes-3460536.md);
не смешивать их с текущим тестом, принятые сноски/сон не возвращать в pending.

**Device-приёмка оригинала закрыта (5448778b, сборка 6c5f4af9):** A1–A6 PASS-A
подтверждён (суммы точные, паритет с run117/118, 0 крашей, drift −3ч healed).
turns/TOC/exact position/cancel/close/smoke малых/separated preload — все
приняты (run118 Block B + этот прогон Block A). Кэш чистый: inx 2 записи без
clobber, оба fingerprint v3, все тёплые хиты. Поиск в Hybrid подтверждён
пользователем (патчи 063/064/065). B1 CPU-bound hash ~11с (dir_hash=11247мс)
закрыт после этого прогона: latency hiding отклонён после тестирования как
сложный в отладке, расчёт хеша переписан — 066b/072 (inspect hash skip,
fingerprint производит `BinaryIndex::build`), cold open 47.7→38.6с (−9.1с),
вердикт 072 PASS. B2 (retained-reopen) и B3 (intraprocess cache miss) не
воспроизведены в чистой сессии.
[Вердикт run118](doc/archive/beta11/beta11-run118-blocka-verdict.md),
[вердикт 072](doc/reports/beta11-072-verdict.md).
Не смешивать их с текущим тестом, принятые сноски/сон не возвращать в pending.

**done / repository policy:** upload-only external/docs не запускают Actions;
проверка по commit message заменена path allowlists, смешанный code/upload commit
остаётся проверяемым. Явный workflow_dispatch для проверки fixture сохраняется.
Правило закреплено в AGENTS; runtime/новая сборка этой правкой не меняются.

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

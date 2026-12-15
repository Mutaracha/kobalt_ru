# Исторический срез плана: большая FB2 с изображениями (закрыто)

Superseded: это не активная очередь. Закрытые слои и приёмки не восстанавливать
и не перетестировать без нового воспроизведения. Текущий статус:
[FB2_FORK_PLAN.md](../../FB2_FORK_PLAN.md).

Перенесено из секции «Закрыто: большая FB2 с изображениями»
[FB2_FORK_PLAN.md](../../FB2_FORK_PLAN.md) и переписано в читаемом виде
(структура: итог → дефекты → слои → хроника приёмок → решения → политика).
Исходный журнальный текст сохранён в git-истории плана (коммит до
`b80819aa`); все ссылки на разборы и вердикты — оригинальные.

---

## Итог

**B11-LARGE-FB2 — device-приёмка закрыта.** Оригинал принят на сборке
`6c5f4af9` (коммит `5448778b`): A1–A6 PASS-A (суммы точные, паритет
run117/118, 0 крашей, drift −3ч healed), turns/TOC/exact position/cancel/
close/smoke малых/separated preload — все приняты (run118 Block B + Block A),
кэш чистый (inx 2 записи без clobber, оба fingerprint v3, все тёплые хиты).
Hybrid-поиск подтверждён пользователем (патчи 063/064/065).
Cold open 203МБ: **47.7→38.6с (−9.1с)** после 072.
[Вердикт Block A](beta11/beta11-run118-blocka-verdict.md),
[вердикт 072](../reports/beta11-072-verdict.md).

## Дефекты B1–B5

| # | Дефект | Итог |
|---|---|---|
| B1 | CPU-bound hash ~11с (`dir_hash=11247мс`) | **Закрыт.** Latency hiding отклонён после тестирования как сложный в отладке; расчёт хеша переписан — 066b/072 (inspect hash skip, fingerprint производит `BinaryIndex::build`), device PASS, smoke малых книг PASS (Block E). В beta12 хеш переведён с SHA-256 на CRC-32 (чекпоинт beta12 в плане). [Вердикт 072](../reports/beta11-072-verdict.md) |
| B2 | retained-reopen | **FIXED (069)**; в последних чистых сессиях не воспроизводился |
| B3 | intraprocess cache miss | **REPRODUCED**, диагностика (071) готова; в последних прогонах не воспроизводился |
| B4 | — | **ПРИНЯТ (067)** |
| B5 | — | **FIXED preventive (070)** |

Границы принятия: edit re-hash и About-скрин не покрывались устройством;
separated large-book preload device check остаётся **отдельным** — ordinary
preload его не заменяет; **057 не считать подходящим device fix**.

## Закрытые слои

| Слой | Содержание | CI | Ссылка |
|---|---|---|---|
| 055 | Raw FB2 >32MiB → отделённая XML-структура + seekable #id image access; shared decoded cache 16MiB, source-generation guards, preview; raw recognition до 256MiB; EPUB/глобальные 64/32MiB budgets и Hybrid tuning без изменений | CI47421503215 все 4 jobs PASS (runtime `6159b5e7`/build100096): parity page/cover/text/pixel, preview/#id, seek/cancel, mutation, eviction, fresh/rebind, parsed-cache/position reopen; локально SHA/export9 + 19 beta11 + 6 scripts | [Результаты и границы](beta11/beta11-fb2-reader-integration.md) |
| 056 | Metadata-only checkpoint после Cancelled для неизменного source (Revoked/changed/poisoned остаются запрещены); реальный ReaderSession close/save/reopen regression | native/Qt5 CI47432668188 PASS (`717add33`/build100097) | [Механизм](beta11/beta11-fb2-close-checkpoint.md) |
| 057→058 | Persistent disk metadata-index вместо process-only (sidecar 2MiB accounted/4MiB encoded, атомарная запись, bounded corruption fallback, full source SHA на новом lease); Decoder с bounded output buffer; cache-aware подготовка до readability probe | CI47443428994 PASS (`4ffca513`/build100101): host index cold5299/warm1192ms, subprocess persistence, engine cache-hit, mutation/corruption/empty/IO | [Механизм](beta11/beta11-fb2-persistent-index.md) |
| 059 | Фикс source-defect preload: optional inspection bind для keyless localResourceFactory; чужой endpoint key отклоняется; реальный ReaderSession cold/warm через preload factory | CI47513951413 PASS (`3bdb6d4e`/build100102) | [Контракт](beta11/beta11-fb2-preload-inspection.md) |
| 059a | Preflight убирает лишний raw-FB2 full hash: explicit ForWorker API (≤64KiB заголовка), OpeningJob инспектирует/hash целиком, binary full verify остаётся; bounded probe/protected decoy/source replacement tests | CI47520644194 (run104) все 4 PASS; первая ревизия падала test-only | [Механизм](beta11/beta11-fb2-worker-preflight.md) |
| 059b | Общий authorized generation для двух full passes: worker inspection фиксирует identity дескриптора (dev/ino/size/mtime/ctime + stat), warm binary reuse пропускает re-hash при точном fingerprint + identity match | CI47531158607 (run107) все 4 PASS; host index warm1411ms, authorized warm12ms skipped=1 | [Device `d2e1349`](beta11/beta11-fb2-device-d2e1349.md) |
| 059c | Логирование: error_code резолвится по локализованному тексту (RU не всегда unknown), nickel-recent-book получает reason busy/rejected | CI47543705557 (run108) все 4 PASS | [Механизм](beta11/beta11-fb2-diagnostic-reasons.md) |
| 059d→059e | (c) read/hash split в opening-phases, (b1) Content-прогресс, (b2) подпись verifying — по device-разбору 059d: единицы ms исправлены (nsecsElapsed), стандартное поведение полосы/хинта возвращено, подпись и Content-колбэк откатаны по решению пользователя | CI47548803875 (run109) все 4 PASS; первая ревизия упала на Linux-сплите 4MiB, fixed | [Механизм](beta11/beta11-fb2-opening-standard.md), [разбор](beta11/beta11-fb2-device-9e84d08.md) |
| 059f | Identity-gate по CPU-вердикту: пропуск raw-FB2 хеша при совпадении `{identity, fingerprint}` записи (168B, atomic, best-effort); сомнение → полный хеш; adopted fingerprint ключует кэши, чтения SHA-verified | CI47561901221 (run112) все 4 PASS (первая ревизия run111 красная — brace balance, fixed) | [Механизм](beta11/beta11-fb2-identity-gate.md) |
| 059g | Per-book слоты (16) + boot-stable identity (size/mtime/ctime, trust change принят); fail-closed сохранён, per-read SHA на месте | CI47647656927 (run113) все 4 PASS (три красные итерации test-only: magic number, Qt `slots` keyword, const QDir) | [Handoff](beta11/beta11-run113-device-handoff.md) |
| 059h | Переезд fb2-кэшей в `.adds/kobalt/userdata/.cache` (= documentCache()) + очистка настройкой; слоты fingerprint (16) + послойные слоты индекса (4), newest-first prune, sweep legacy; evict удаляет 2 слота книги, clear — директорию; событие `fb2_removed` | CI47692477423 (run114) все 4 PASS (одна красная: QDir::Hidden, fixed) | [Пошаговый handoff](beta11/beta11-run114-device-handoff.md) |
| 059i | TZ-иммунный gate: v3-записи `KFB2FP03` с head/tail-сэмплами 64KB, heal равного часового сдвига обеих меток с перезаписью под живые штампы, `fingerprint_healed` в opening-phases; контракты: квант ±, правка мимо, v2 мимо, детерминизм | CI47707568613 все 4 SUCCESS | [Решение D13](../fork-decisions.md), [приёмка run116](beta11/beta11-run116-device-verdict.md) |
| 061 | Телеметрия gate-решений: `fingerprint_compared`/`drift_mt_s`/`drift_ct_s`/`record` в opening-phases; v2/none/invalid различаются, промахи fail closed | CI47839572696 все 4 SUCCESS; run117 PASS (телеметрия везде, пойман heal +10800, stale-inx закрыт хитом) | [Решение D14](../fork-decisions.md), [вердикт run117](beta11/beta11-run117-device-verdict.md) |
| 062 | Фазовая телеметрия импорта: binidx в fb2-binary-index (`index_cache`/`verify`/`build_ms`, build scan/xml, `index_save_ms`), ленивый decode — счётчики в resource statistics, фазы модели в opening-phases (`model_prepare/parse/paginate_ms`) | CI47880287486 все 4 SUCCESS; приёмка run118 PASS | [Решение D15](../fork-decisions.md), [скоуп](beta11/beta11-062-import-telemetry-scope.md) |

## Хроника device-приёмок

| Прогон | Итог |
|---|---|
| upload `3460536` (runtime `6159b5e7`) | Пользователь подтвердил открытие, обложку, фоновый подсчёт. Первый запуск 70.312s (Hybrid prefix), повторный 91.137s (saved position → whole layout), оба cache miss, saved=false. Найден конфликт normal close/cancelSource → BinaryDocument.valid → resourceError → отказ cache save. [Разбор](beta11/beta11-large-fb2-device-3460536.md) |
| device `03ed6e6` | saved=true (2/1ms), оба завершённых открытия model_cache_hit=true, layout принят. Total 72196/62501ms (первое с interrupted, не cold); повтор ~37.7s + inspect 11.2s, pagination 11ms. [Разбор](beta11/beta11-fb2-device-03ed6e6.md) |
| device `f17c339` | Два открытия 61481/36084ms, index 31510/11266ms, metadata_reused=false/true, model cache hit, saved=true/1ms. Disk reuse подтверждён. Два preload ready=false + одно cancelled — причина мгновенного отказа не установлена. [Разбор](beta11/beta11-fb2-device-f17c339.md) |
| device `ee4aaae` | Обычный FB2 preload ready=true/1157ms (не считать проверкой separated preload). Оригинал: total 40099/36068ms, disk binary + model cache hit, saved=true/9,1ms, rejection пуст. [Разбор](beta11/beta11-fb2-device-ee4aaae.md) |
| device `d2e1349` | Два тёплых foreground открытия оригинала total 16682/13908ms, binary 110/118ms verification_skipped=true, worker directory ~11–12s — единственный полный проход. Model cache hit, saved 1ms, RSS max 179184KiB. Бонус: separated preload ready=true/25.5s. [Разбор](beta11/beta11-fb2-device-d2e1349.md) |
| device `4a9c87f` | Разбор059d: split нулевой — баг единиц (ms vs nsecs); подпись verifying не доставлена (гонки); Content-окно 0–3% заморожено по дизайну STAGE. [Разбор](beta11/beta11-fb2-device-9e84d08.md) |
| run110, device `3389637` | Сплит ненулевой (read 325–1028мс), hash ~10.9–11.3с стабильно, CPU-bound ~97% → цель SHA-путь. Preload ready=true/13616мс; BINIDX skipped x3, регрессий нет. Smoke малых книг отсутствовал — открыт тогда, закрыт позже (Block E). [Handoff](beta11/beta11-run110-device-handoff.md), [разбор](beta11/beta11-fb2-device-57c7925.md) |
| device `5036699` (лог059f) | Gate cold→warm PASS: большая книга 12437мс/false → 0–1мс/true (~18с → ~0.4с), обычная 88→0мс, EPUB dir=2мс. Повторный хеш после малой книги — предсказанный single-slot eviction; «быстро после ребута» — preload. Smoke малых книг PASS; edit re-hash и About не покрыты. [Разбор](beta11/beta11-fb2-device-b46a8fd.md) |
| run113, диагностика `8be07b3` | Устройство молча осталось на `b46a8fd` — проверки 059g НЕ выполнены; подтверждены eviction + промах после рестарта; P2 (parsed-кэш после ребута) не универсален. [Вердикт](beta11/beta11-fb2-device-5ff7573.md) |
| run114, device `39e3dc9` | No-eviction PASS, оба evict PASS (`fb2_removed` 2/0), послойный индекс PASS (109мс против 31.5с), clear-all PASS. **FAIL шага 3:** gate после ребута мимо (полный rehash 11.3с при целых parsed/index — дрейф mtime/ctime меток через маунт). P2 воспроизведён без ребута (clobber `.inx` + purge либо flip имени по `dom_version`). [Вердикт](beta11/beta11-fb2-device-bf8eddc.md) |
| run115, дампы `7fe3e4d` | Фаза A — дрейф: метки −10800с ровно через ребут-1 (удаление исключено), ребут-2 чистый. Фаза B — CLOBBER+PURGE: B4 без large `.cr3`, B5 25.6с при gate+index hit (P2 с послойным разделением). [Handoff](beta11/beta11-run115-device-handoff.md), [вердикт](beta11/beta11-run115-device-verdict.md) |
| run116, дамп `45cf28d` | PASS: P2 458мс exact-hit, P3-preload 3.5с reused+healed (дрейф −3ч закрыт), P5 gate-hit; P4-долгота (3.5с) — холодная модель движка, не gate. [Handoff](beta11/beta11-run116-device-handoff.md), [вердикт](beta11/beta11-run116-device-verdict.md) |
| run117 | Телеметрия 061 везде, пойман heal +10800, stale-inx закрыт хитом. [Вердикт](beta11/beta11-run117-device-verdict.md) |
| run118 (combined) | Приёмка 062 + Block A/B: A1–A6 PASS-A, turns/TOC/exact position/cancel/close/smoke/separated preload приняты, Hybrid-поиск 063/064/065 подтверждён. [Handoff](beta11/beta11-run118-combined-device-handoff.md), [вердикт Block A](beta11/beta11-run118-blocka-verdict.md) |
| Финал: `5448778b` (build `6c5f4af9`) | **Device-приёмка оригинала закрыта** — см. «Итог». B2/B3 в чистой сессии не воспроизведены. [Вердикт](beta11/beta11-run118-blocka-verdict.md) |

На момент журнала (до финальной приёмки) действовало «Остальные картинки/TOC
navigation/exact saved position/cancel — ещё не приняты»; позже всё принято
(run118 Block B + финальный прогон) — устаревшее состояние сохранено только в
git-истории плана.

## Решения и согласования

- **D13** — TZ-иммунный gate (059i); **D14** — телеметрия gate-решений (061);
  **D15** — фазовая телеметрия импорта (062):
  [doc/fork-decisions.md](../fork-decisions.md).
- **059e (пользователь):** стандартное поведение полосы и хинта возвращается,
  подпись `opening.verifying` и Content-колбэк откатываются; в работу берутся
  фикс единиц мс и регресс-тесты.
- **059g:** оба кандидата сразу (16 слотов + stable identity), trust change
  принят; пересчёт страниц малого FB2 после рестарта — open logic, не display.
- **2026-12-05:** RU `about.by_author` → «Nico Verbruggen», подпись
  «Сделано с ♥ Nico Verbruggen» (EN апстримный без изменений) — вложением в
  runtime-слой, не отдельно.
- **B1 (пользователь):** latency hiding отклонён как сложный в отладке;
  хеш переписан (066b/072).

## Политика репозитория (закрыта)

Upload-only external/docs не запускают Actions; проверка по commit message
заменена path allowlists, смешанный code/upload commit остаётся проверяемым;
явный workflow_dispatch для проверки fixture сохраняется. Правило закреплено
в AGENTS; runtime/новая сборка этой правкой не меняются.

Старые unrelated crashes рассмотрены
[отдельно](beta11/beta11-separate-crashes-3460536.md) — не смешивать их с
текущим тестом, принятые сноски/сон не возвращать в pending.

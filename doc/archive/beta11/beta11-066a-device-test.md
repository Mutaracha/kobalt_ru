# Тест 066a: FB2 cold-open hash progress (latency hiding)

**Сборка:** CI run `48159566538` (commit `880c68b0`), SUCCESS за 6m41s
**Артефакт:** `Kobalt-ru-beta11-candidate-qt5-UNVERIFIED-880c68b0e6f473fe01eae21a3d401beb90596016` (48 МБ)
**Overlay:** `Kobalt-ru-beta11-reader-library-qt5-880c68b0...` (7 МБ) — при совместимом Bootstrap
**Run URL:** https://github.com/Mutaracha/kobalt_ru/actions/runs/48159566538
**Патч:** `066a-fb2-hash-progress` (28-й в серии до консолидации → теперь **064-fb2-hash-progress**, 17-й)

> Артефакт нельзя скачать из sandbox (Azure blob не в разрешённых хостах).
> Скачайте вручную из GitHub UI или `gh run download 48159566538` на своей стороне.

## Что меняет 066a

Холодное открытие большого raw FB2 (~203 МБ) хеширует полный контент в
`inspectFb2` (~11с) — раньше UI показывал замороженный progress bar.
066a передаёт `OpeningStage::Content` reporter через `Publication::inspect` →
`inspectFb2` в hash loop, чтобы bar двигался 0→100%.

- Тёплый путь (identity gate HIT) возвращается ДО hash loop → bar не показывается, открытие мгновенное.
- Legacy sha256 re-hash (старые сохранения без fingerprint) уже сообщал прогресс — 066a заполняет только современный fingerprint-путь.
- EPUB не затронут (другой pipeline).

## Подготовка

- Сохранить резервную копию `.adds/kobalt` перед тестом.
- **P0.** В диагностике `startup`: `source_commit` начинается с `880c68b0`.
  Если другая сборка — фаз не пишет (или пишет без 066a), сверять до разбора.
- Книги для теста:
  - Большой FB2 (оригинал ~203 МБ из run118 Block A) — для замера hash ~11с
  - `119-2-HYBRID-B.fb2` и `119-5-HYBRID-A.fb2` — малые Hybrid-книги
  - Любой EPUB — контроль (не затронут)

## Блок C. Progress reporting

### C1 (главное). Cold open большого FB2 — bar движется

Debug → **Clear caches** (все) → открыть большой FB2 (203 МБ).

ОЖИДАЕТСЯ:
- Loader/progress bar **движется** 0→100% в первой фазе (~11с hash), а не стоит замороженным
- После hash — нормальный переход к тексту (model work ~25с)
- Общее время cold open ~68с (как в run118 A1, 066a не меняет время — только UX)

✅ PASS: bar заметно движется во время hash
❌ FAIL: bar заморожен на одном значении >2с во время hash

### C2. Warm open (reopen) — мгновенный

После C1 (книга открыта, кеш тёплый) → закрыть книгу → открыть снова.

ОЖИДАЕТСЯ:
- Открытие быстрое (~400мс, identity gate HIT + cache)
- Progress bar либо не показывается, либо мелькает очень коротко
- `fingerprint_reused=true` в opening-phases логе

✅ PASS: reopen < 1с, bar не зависает
❌ FAIL: reopen долго (>5с) или bar показывает долгий progress

### C3. Post-reboot open

После C1 → перезагрузить устройство → открыть ту же книгу.

ОЖИДАЕТСЯ:
- Identity gate healed (drift −3600с через content samples)
- `fingerprint_reused=true`, `fingerprint_healed=true` в логе
- Открытие быстрое (~4с), без долгого hash progress bar

✅ PASS: post-reboot < 5с, gate healed
❌ FAIL: post-reboot делает полный hash (bar 0→100% за ~11с)

### C4. Cancel во время hash

Clear caches → начать открытие большого FB2 → **прервать** (back / выйти) во время hash progress.

ОЖИДАЕТСЯ:
- Открытие отменяется, возврат в библиотеку
- Нет зависания, нет crash
- При повторном открытии — нормальный ход

✅ PASS: cancel работает во время hash
❌ FAIL: cancel игнорируется или crash

### C5. Малый FB2 — progress работает

Открыть `119-2-HYBRID-B.fb2` (малый, <32МБ) после clear caches.

ОЖИДАЕТСЯ:
- Холодное открытие быстрое (~3-4с)
- Hash очень короткий, progress bar мелькает (не зависает)
- Нет binary index (binidx gate 055 не срабатывает <32МБ) — inspection hash остаётся

✅ PASS: малый FB2 открывается без зависания bar
❌ FAIL: bar зависает даже на малом FB2

### C6. EPUB — контроль (не затронут)

Открыть любой EPUB после clear caches.

ОЖИДАЕТСЯ:
- Нормальное открытие, без изменений
- Progress bar ведёт себя как раньше

✅ PASS: EPUB без изменений
❌ FAIL: EPUB сломан

## Блок D. Телеметрия (opening-phases)

После каждого открытия — проверить лог `opening-phases`:

| Поле | C1 (cold) | C2 (warm) | C3 (reboot) |
|---|---|---|---|
| `directory_hash_ms` | ~11000 | ~0 | ~0 |
| `fingerprint_reused` | false | true | true |
| `fingerprint_healed` | false | false | true |
| `fingerprint_compared` | false | true | true |
| `fingerprint_record` | "none" | "v3" | "v3" |

✅ PASS: split корректный, gate работает как в run118
❌ FAIL: warm/reboot показывает directory_hash_ms ~11000 (gate сломан)

## Итог

- **PASS-066a:** C1 bar движется + C2/C3 мгновенные + C4 cancel + C5 малый OK + C6 EPUB OK + D split корректный
- **PARTIAL:** bar движется но есть регрессия на warm/reboot → Investigate
- **FAIL:** bar заморожен или regression на каком-то пути → Rollback

## Что НЕ тестируется здесь

- B2 (retained-reopen) — нужен отдельный тест (retained path без library exit)
- B3 (49s idle cache miss) — нужен отдельный тест
- B4 (normalize_text_colors) — всегда reproducible, perf only
- B5 (DOM_VERSION bump) — latent
- 066b (SHA-path) — design-документ написан, реализация отложена

## Связанные документы

- Scope: `doc/archive/beta11/beta11-b1-b2-b5-scope.md`
- 066b design: `doc/reports/beta11-066b-design.md`
- Block A verdict (run118): `doc/archive/beta11/beta11-run118-blocka-verdict.md`
- Combined handoff: `doc/archive/beta11/beta11-run118-combined-device-handoff.md`

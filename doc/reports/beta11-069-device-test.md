# Тест 069: B2 fix — preserve full_ across rebindResources

**Сборка:** CI run `48383415257` (commit `b872f7a5`), SUCCESS
**Артефакт:** `Kobalt-ru-beta11-candidate-qt5-UNVERIFIED-b872f7a5...` (48 МБ)
**Overlay:** `Kobalt-ru-beta11-reader-library-qt5-b872f7a5...` (7 МБ)
**Run URL:** https://github.com/Mutaracha/kobalt_ru/actions/runs/48383415257
**Патч:** `069-preserve-full-rebind` (31-й в серии до консолидации → теперь в **065-fb2-defect-fixes**, 18-й)

> Скачайте вручную (Azure blob не доступен из sandbox).

## Что делает 069

`rebindResources()` вызывал `dropSideDocuments()`, который безусловно сбрасывал
`full_` (whole-book background document). На retained reopen это приводило к
потере готового `full_` → rebuild → «Расчёт…» (B2).

Фикс: `full_`, `fullKey_`, `fullSize_` сохраняются через `dropSideDocuments()`
(move aside → drop → restore). Side documents (building_, ahead_, kept_) всё
ещё сбрасываются.

## Тест — повторить B2 сценарий (Test 2: no page turn)

Тот же сценарий что воспроизвёл B2 в 958f3540 (Test 2):

1. **Clear caches** → открыть свежий Hybrid FB2 **без сохранённой позиции**
   (`slice=True`)
2. Дождаться `full-document-ready` (footer показывает реальные страницы)
3. **Закрыть книгу БЕЗ перелистывания** (сразу после расчёта)
4. **Retained reopen** той же книги
5. Проверить: показывает ли страницы сразу или «Расчёт…»?

### ОЖИДАНИЕ (с фиксом 069):

- Retained reopen показывает страницы **сразу** (без «Расчёт…»)
- `full-document-reset` событие: 0 (full_ не сброшен)
- Background work: `Full document` completed=True быстро (full_ preserved)

✅ PASS: retained reopen без «Расчёт…» → B2 fixed
❌ FAIL: retained reopen показывает «Расчёт…» → B2 still reproduced

## Дополнительно: Test 1 (page turn) — regression check

1. Cold open slice=True → дождаться full-ready
2. **Перелистнуть на одну страницу** вперёд
3. Close → retained reopen
4. Должно показать full-book страницы сразу (как раньше)

✅ PASS: без regression (Test 1 продолжает работать)

## P0

`source_commit` в `startup` начинается с `b872f7a5`.

## Что искать в логах

```
full-document-ready: key=XXXX size=WxH pages=658    ← build-time (cold)
[close without page turn]
[retained reopen]
full-document-reset: 0 events                       ← full_ NOT reset (fix works)
Full document work: completed=True fast             ← full_ preserved
```

Если `full-document-reset` появляется → фикс не сработал, приложить логи.

## Связанные

- B2 root cause: `doc/archive/beta11/beta11-b2-rootcause.md`
- 068 device test: `doc/reports/beta11-068-device-test.md`
- B2+B3+B4 verdict: `doc/archive/beta11/beta11-b2-b3-b4-verdict.md`
